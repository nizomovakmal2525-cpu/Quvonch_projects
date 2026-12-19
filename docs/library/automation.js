// Dedicated signing and encryption keys. Guest sync credentials cannot control uploads.
import {schnorr} from './schnorr.js';
const enc=new TextEncoder(), dec=new TextDecoder();
const hex=a=>Array.from(a,b=>b.toString(16).padStart(2,'0')).join('');
const hash=async text=>new Uint8Array(await crypto.subtle.digest('SHA-256',enc.encode(text)));
const digest=e=>hash(JSON.stringify([0,e.pubkey,e.created_at,e.kind,e.tags,e.content]));
const kind=30078, tag='youtube-switch-v1';
const relays=['wss://relay.damus.io','wss://nos.lol','wss://relay.primal.net'];

function exchange(url,pubkey,event){
  return new Promise(resolve=>{
    const ws=new WebSocket(url), received=[];
    const timer=setTimeout(()=>finish(null),9000);
    function finish(value){ clearTimeout(timer); resolve(value); ws.close(); }
    ws.onerror=ws.onclose=()=>{clearTimeout(timer);resolve(null);};
    ws.onopen=()=>ws.send(JSON.stringify(event?['EVENT',event]:
      ['REQ','auto',{authors:[pubkey],kinds:[kind],'#d':[tag]}]));
    ws.onmessage=msg=>{
      try{
        const [type,id,value]=JSON.parse(msg.data);
        if(event){
          if(type==='OK'&&id===event.id)finish(value===true);
        }else if(id==='auto'){
          if(type==='EVENT'&&received.length<10)received.push(value);
          if(type==='EOSE')finish(received);
        }
      }catch{finish(null);}
    };
  });
}

const unpack=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
function settings(input){
  // Old clients stored only a switch, before the schedule was editable.
  if(input==='on'||input==='off')return {enabled:input==='on',limit:10,time:'04:00'};
  const {enabled,limit,time}=input;
  if(typeof enabled!=='boolean'||!Number.isInteger(limit)||limit<1||limit>100||
    typeof time!=='string'||!/^([01]\d|2[0-3]):[0-5]\d$/.test(time))throw Error('invalid settings');
  return {enabled,limit,time};
}

export async function controller(sync,reader){
  const secret=reader?null:await hash('youtube-control-sign:'+sync);
  const pubkey=reader?reader.control:hex(schnorr.getPublicKey(secret));
  const raw=reader?unpack(reader.controlKey):await hash('youtube-control-key:'+sync);
  const key=await crypto.subtle.importKey('raw',raw,'AES-GCM',false,reader?['decrypt']:['encrypt','decrypt']);
  const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
  async function read(retry=true){
    const replies=await Promise.all(relays.map(url=>exchange(url,pubkey)));
    if(replies.filter(Boolean).length<2){
      if(!retry)throw Error('offline');
      await wait(2300);
      return read(false);
    }
    const events=[];
    for(const reply of replies){
      if(!reply)continue;
      for(const e of reply){
        if(e.kind!==kind||e.pubkey!==pubkey||e.tags?.[0]?.[1]!==tag||e.content.length>256)continue;
        const id=await digest(e);
        if(hex(id)!==e.id||!schnorr.verify(e.sig,id,pubkey))continue;
        const bytes=Uint8Array.from(atob(e.content),c=>c.charCodeAt(0));
        const data=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.slice(0,12)},key,bytes.slice(12));
        const text=dec.decode(data);
        const value=settings(text.startsWith('{')?JSON.parse(text):text);
        events.push({id:e.id,at:e.created_at,...value});
      }
    }
    const last=events.sort((a,b)=>b.at-a.at||a.id.localeCompare(b.id))[0];
    if(!last)return null;
    last.confirmed=replies.filter(r=>r?.some(e=>e.id===last.id)).length>=2;
    return last;
  }
  async function set(enabled,expected,options){
    const before=await read();
    if((before?.id??null)!==expected)throw Error('changed');
    const valueToSave=settings({enabled,limit:options?.limit??before?.limit??10,
      time:options?.time??before?.time??'04:00'});
    const iv=crypto.getRandomValues(new Uint8Array(12));
    const value=await crypto.subtle.encrypt({name:'AES-GCM',iv},key,enc.encode(JSON.stringify(valueToSave)));
    const content=btoa(String.fromCharCode(...iv,...new Uint8Array(value)));
    const created_at=Math.max(Math.floor(Date.now()/1000),(before?.at||0)+1);
    const event={pubkey,kind,tags:[['d',tag]],content,created_at};
    const id=await digest(event);
    event.id=hex(id);
    event.sig=hex(schnorr.sign(id,secret));
    // Retry only this exact signed change. Never replace a concurrent edit on retry.
    let publish=true;
    for(const delay of [0,2500,6500]){
      if(delay)await wait(delay);
      if(publish){
        await Promise.all(relays.map(url=>exchange(url,pubkey,event)));
        await wait(500);
      }
      let result;
      try{result=await read(false);}
      catch(err){
        if(err.message!=='offline')throw err;
        publish=false;
        continue;
      }
      if(result?.id===event.id&&result.confirmed)return result;
      if(result&&result.id!==event.id&&result.id!==expected)throw Error('changed');
      publish=result?.id===event.id||(result?.id??null)===expected;
    }
    throw Error('unconfirmed');
  }
  return reader?{read}:{read,set};
}

export async function decodePanel(sync,raw,reader){
  const key=await crypto.subtle.importKey('raw',reader?unpack(reader.calendar):await hash('youtube-panel:'+sync),'AES-GCM',false,['decrypt']);
  const data=await crypto.subtle.decrypt({name:'AES-GCM',iv:raw.slice(0,12)},key,raw.slice(12));
  return JSON.parse(dec.decode(data));
}
