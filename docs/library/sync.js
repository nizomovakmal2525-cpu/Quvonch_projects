// NIP-78. One replaceable encrypted snapshot per device. A separate secret
// derived from the pairing code signs events, so relays cannot forge updates.
import {schnorr} from './schnorr.js';
const relays=['wss://relay.damus.io','wss://nos.lol','wss://relay.primal.net'];
const utf8=new TextEncoder();
const hex=bytes=>Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('');
const hash=async s=>new Uint8Array(await crypto.subtle.digest('SHA-256',utf8.encode(s)));
const random=()=>crypto.getRandomValues(new Uint8Array(12));
const eventId=e=>hash(JSON.stringify([0,e.pubkey,e.created_at,e.kind,e.tags,e.content]));
const kind=30078;

export async function connect(code,ui){
  const reader=ui.reader;
  const secret=reader?null:await hash('sign:'+code);
  const pubkey=reader?reader.pubkey:hex(schnorr.getPublicKey(secret));
  const bytes=reader?Uint8Array.from(atob(reader.aes),c=>c.charCodeAt(0)):await hash('encrypt:'+code);
  const aes=await crypto.subtle.importKey('raw',bytes,'AES-GCM',false,reader?['decrypt']:['encrypt','decrypt']);
  const store=(reader?'quvonch.viewer.snapshot.':'quvonch.state.')+pubkey;
  const saved=JSON.parse(localStorage.getItem(store)||'null');
  const device=saved?.device||hex(random());
  let clock=saved?.clock||0;
  const state=new Map(saved?.entries);
  const sockets=new Set(), ready=new Set(), seen=new Set();
  let latest, acknowledged=false, timer, revision=0;

  // Each field has its own clock. False values are retained to prevent
  // an older offline device from bringing back a removed checkmark.
  function merge(entries){
    let changed=false;
    for(const [id,value] of entries){
      if(reader && id[0]!=='u')continue;
      const old=state.get(id);
      if(!old||value[0]>old[0]||(value[0]===old[0]&&value[1]>old[1])){
        state.set(id,value);
        changed=true;
      }
    }
    return changed;
  }
  function persist(){
    localStorage.setItem(store,JSON.stringify({device,clock,entries:[...state]}));
  }
  function apply(){
    const groups={u:new Set(),s:new Set()};
    for(const [id,value] of state)if(value[2])groups[id[0]].add(id.slice(1));
    ui.apply(groups.u,groups.s);
  }
  for(const [type,items] of Object.entries(ui.initial)){
    for(const id of items)if(!state.has(type+id))state.set(type+id,[1,device,true]);
  }
  function status(){
    const ok=(reader||acknowledged) && ready.size>0;
    ui.status(ok,ok?'Sinxronlash faol. Belgilar serverda saqlandi.':
      'Tasdiq kutilmoqda. Belgilar shu qurilmada saqlangan. Ulanish avtomatik qayta tekshiriladi.');
  }
  function publish(ws){
    if(!reader && latest && ws.readyState===1)ws.send(JSON.stringify(['EVENT',latest]));
  }
  async function sign(version){
    const iv=random();
    const cipher=await crypto.subtle.encrypt({name:'AES-GCM',iv},aes,utf8.encode(JSON.stringify([...state])));
    const content=btoa(String.fromCharCode(...iv,...new Uint8Array(cipher)));
    const event={pubkey,kind,tags:[['d',device]],content,created_at:clock};
    const id=await eventId(event);
    if(version!==revision)return;
    event.id=hex(id);
    event.sig=hex(schnorr.sign(id,secret));
    latest=event;
    sockets.forEach(publish);
  }
  function queue(){
    if(reader)return;
    clearTimeout(timer);
    latest=null;
    acknowledged=false;
    status();
    const version=++revision;
    timer=setTimeout(()=>{
      clock=Math.max(clock+1,Math.floor(Date.now()/1000));
      persist();
      sign(version).catch(status);
    },450);
  }
  if(!reader)ui.onChange((type,id,checked,when=Date.now())=>{
    const field=type+id;
    state.set(field,[Math.max(when,(state.get(field)?.[0]||0)+1),device,checked]);
    persist();
    queue();
  });
  window.addEventListener('storage',e=>{
    if(e.key===store&&e.newValue){
      const data=JSON.parse(e.newValue);
      clock=Math.max(clock,data.clock);
      if(merge(data.entries))apply();
    }
  });
  async function receive(e){
    if(e.kind!==kind||e.pubkey!==pubkey||seen.has(e.id)||e.content.length>100000)return;
    const id=await eventId(e);
    if(hex(id)!==e.id||!schnorr.verify(e.sig,id,pubkey))return;
    const bytes=Uint8Array.from(atob(e.content),c=>c.charCodeAt(0));
    const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.slice(0,12)},aes,bytes.slice(12));
    seen.add(e.id);
    if(merge(JSON.parse(new TextDecoder().decode(plain)))){
      persist();
      apply();
      queue();
    }
  }
  function open(url){
    const ws=new WebSocket(url);
    const timeout=setTimeout(()=>{if(!ready.has(ws))ws.close();},15000);
    ws.onopen=()=>{
      sockets.add(ws);
      ws.send(JSON.stringify(['REQ','marks',{authors:[pubkey],kinds:[kind]}]));
    };
    ws.onmessage=async msg=>{
      try{
        const [type,sub,data]=JSON.parse(msg.data);
        if(type==='EVENT'&&sub==='marks')await receive(data);
        if(type==='EOSE'&&sub==='marks'){
          ready.add(ws);
          publish(ws);
          status();
        }
        if(type==='OK'&&latest?.id===sub&&data===true){
          acknowledged=true;
          status();
        }
      }catch{/* Ignore malformed or unauthenticated relay messages. */}
    };
    ws.onclose=()=>{
      clearTimeout(timeout);
      sockets.delete(ws);
      ready.delete(ws);
      status();
      setTimeout(()=>open(url),15000);
    };
  }
  persist();
  apply();
  queue();
  relays.forEach(open);
  window.addEventListener('online',()=>{
    for(const ws of sockets)ws.close();
  });
  document.addEventListener('visibilitychange',()=>{
    if(!document.hidden)for(const ws of sockets)if(ws.readyState===1)
      ws.send(JSON.stringify(['REQ','marks',{authors:[pubkey],kinds:[kind]}]));
  });
}
