// Independent NIP-78 event namespace. Readers get the public verification key only.
import {schnorr} from './schnorr.js';
const enc=new TextEncoder(), dec=new TextDecoder();
const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,'0')).join('');
const hash=async s=>new Uint8Array(await crypto.subtle.digest('SHA-256',enc.encode(s)));
const digest=e=>hash(JSON.stringify([0,e.pubkey,e.created_at,e.kind,e.tags,e.content]));
const urls=['wss://relay.damus.io','wss://nos.lol','wss://relay.primal.net'];
const unpack=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
const prefix='ideas-v1-';
async function zip(bytes,expand=false){
  const stream=new Blob([bytes]).stream().pipeThrough(expand?new DecompressionStream('gzip'):new CompressionStream('gzip'));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}
function exchange(url,pubkey,events=[]){
  return new Promise(resolve=>{
    let ws;
    try{ws=new WebSocket(url);}catch{return resolve(null);}
    const results=[], pending=new Set(events.map(e=>e.id));
    const end=data=>{clearTimeout(timer);resolve(data);ws.close();};
    const timer=setTimeout(()=>end(null),11000);
    ws.onclose=ws.onerror=()=>{clearTimeout(timer);resolve(null);};
    ws.onopen=()=>{
      if(events.length)for(const e of events)ws.send(JSON.stringify(['EVENT',e]));
      else ws.send(JSON.stringify(['REQ','ideas',{authors:[pubkey],kinds:[30078],limit:1000}]));
    };
    ws.onmessage=m=>{
      try{
        const [kind,id,e]=JSON.parse(m.data);
        if(kind==='OK'&&e===true&&pending.delete(id)&&!pending.size)end([]);
        if(id!=='ideas')return;
        if(kind==='EVENT'&&e.tags?.[0]?.[1]?.startsWith(prefix))results.push(e);
        if(kind==='EOSE')end(results);
      }catch{end(null);}
    };
  });
}
export async function ideaStore(sync,reader,storage=localStorage){
  const secret=reader?null:await hash('youtube-control-sign:'+sync);
  const pubkey=reader?reader.control:hex(schnorr.getPublicKey(secret));
  const seed=reader?unpack(reader.calendar):await hash('youtube-panel:'+sync);
  const key=await crypto.subtle.importKey('raw',await hash('ideas:'+hex(seed)),'AES-GCM',false,reader?['decrypt']:['encrypt','decrypt']);
  const saved='studio.ideas.v1.'+pubkey;
  const log=new Map(), rows=new Map();
  const pending=new Set();
  async function merge(events){
    for(const e of events){
      if(!e||log.has(e.id)||e.pubkey!==pubkey||e.kind!==30078||e.content.length>60000||e.tags?.[0]?.[0]!=='d'||!e.tags[0][1].startsWith(prefix))continue;
      const id=await digest(e);
      if(hex(id)!==e.id||!schnorr.verify(e.sig,id,pubkey))continue;
      const bytes=unpack(e.content);
      const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.slice(0,12)},key,bytes.slice(12));
      const batch=JSON.parse(dec.decode(await zip(plain,true)));
      log.set(e.id,e);
      for(const item of batch){
        const old=rows.get(item.id);
        if(!old||item.changed>old.changed||item.changed===old.changed&&e.id>old.version)
          rows.set(item.id,{...item,version:e.id});
      }
    }
  }
  function persist(){
    const active=new Set([...rows.values()].map(r=>r.version));
    for(const id of log.keys())if(!active.has(id)&&!pending.has(id))log.delete(id);
    storage.setItem(saved,JSON.stringify({events:[...log.values()],pending:[...pending]}));
  }
  async function restore(){
    const cached=JSON.parse(storage.getItem(saved)||'{}');
    await merge(cached.events||[]);
    if(!reader)for(const id of cached.pending||[])if(log.has(id))pending.add(id);
  }
  async function flush(){
    if(reader||!pending.size)return;
    const active=new Set([...rows.values()].map(r=>r.version));
    for(const id of pending)if(!active.has(id))pending.delete(id);
    if(!pending.size){persist();return;}
    const ids=[...pending];
    const replies=await Promise.all(urls.map(url=>exchange(url,pubkey,ids.map(id=>log.get(id)))));
    if(replies.filter(Boolean).length>=2)for(const id of ids)pending.delete(id);
    persist();
  }
  async function refresh(){
    await restore();
    const results=await Promise.all(urls.map(url=>exchange(url,pubkey)));
    await merge(results.filter(Boolean).flat());
    persist();
    await flush();
    return results.some(Boolean)&&!pending.size;
  }
  async function pack(batch){
    const stream=await zip(enc.encode(JSON.stringify(batch)));
    if(stream.length>30000){
      if(batch.length===1)throw Error('size');
      const mid=Math.floor(batch.length/2);
      return [...await pack(batch.slice(0,mid)),...await pack(batch.slice(mid))];
    }
    const iv=crypto.getRandomValues(new Uint8Array(12));
    const cipher=await crypto.subtle.encrypt({name:'AES-GCM',iv},key,stream);
    const e={pubkey,created_at:Math.floor(Date.now()/1000),tags:[['d',prefix+crypto.randomUUID()]],kind:30078,
      content:btoa(String.fromCharCode(...iv,...new Uint8Array(cipher)))};
    const id=await digest(e);
    e.id=hex(id);
    e.sig=hex(schnorr.sign(id,secret));
    return [e];
  }
  async function save(batch){
    await restore();
    if(batch.some(r=>rows.get(r.id)?.version!==r.version))throw Error('conflict');
    const events=await pack(batch.map(({version,...r})=>({...r,changed:Math.max(Date.now(),(r.changed||0)+1)})));
    await merge(events);
    for(const e of events)pending.add(e.id);
    persist();
    await flush();
    return !pending.size;
  }
  await restore();
  return reader?{rows,refresh}:{rows,refresh,save,waiting:id=>id?pending.has(id):pending.size>0};
}
