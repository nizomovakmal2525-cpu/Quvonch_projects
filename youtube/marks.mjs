// Same signed, encrypted snapshots as docs/library/sync.js. Never overwrite a human device.
import {schnorr} from '../docs/library/schnorr.js';
import {createHash, randomBytes} from 'node:crypto';
import {readFileSync} from 'node:fs';
const {sync, updates}=JSON.parse(readFileSync(0,'utf8'));
const hash=x=>createHash('sha256').update(x).digest();
const hex=x=>Buffer.from(x).toString('hex');
const sk=hash('sign:'+sync), pubkey=hex(schnorr.getPublicKey(sk));
const aes=await crypto.subtle.importKey('raw',hash('encrypt:'+sync),'AES-GCM',false,['encrypt','decrypt']);
const digest=e=>hash(JSON.stringify([0,e.pubkey,e.created_at,e.kind,e.tags,e.content]));
const device='quvonch-youtube-v1', states=new Map(), seen=new Set();
let clock=0;
async function read(e){
  if(e?.pubkey!==pubkey||e.kind!==30078||seen.has(e.id)||e.content.length>100000)return;
  const id=digest(e);
  if(hex(id)!==e.id||!schnorr.verify(e.sig,id,pubkey))return;
  const buf=Buffer.from(e.content,'base64');
  const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:buf.subarray(0,12)},aes,buf.subarray(12));
  seen.add(e.id);
  if(e.tags.some(([k,v])=>k==='d'&&v===device))clock=Math.max(clock,e.created_at);
  for(const [field,value] of JSON.parse(Buffer.from(plain).toString())){
    if(!field.startsWith('u'))continue;
    const prev=states.get(field);
    if(!prev||value[0]>prev[0]||(value[0]===prev[0]&&value[1]>prev[1]))states.set(field,value);
  }
}
const relays=['wss://relay.damus.io','wss://nos.lol','wss://relay.primal.net'];
function exchange(url,event){
  return new Promise(resolve=>{
    const ws=new WebSocket(url);
    const timer=setTimeout(()=>finish(false),15000);
    function finish(ok){clearTimeout(timer);resolve(ok);ws.close();}
    ws.onerror=ws.onclose=()=>{clearTimeout(timer);resolve(false);};
    ws.onopen=()=>ws.send(JSON.stringify(event?['EVENT',event]:['REQ','marks',{authors:[pubkey],kinds:[30078]}]));
    let pending=Promise.resolve();
    ws.onmessage=msg=>{
      pending=pending.then(async()=>{
        const [kind,sub,data]=JSON.parse(msg.data);
        if(event){
          if(kind==='OK'&&sub===event.id)finish(data===true);
          return;
        }
        if(sub!=='marks')return;
        if(kind==='EVENT')await read(data);
        if(kind==='EOSE')finish(true);
      }).catch(()=>finish(false));
    };
  });
}
const reads=(await Promise.all(relays.map(url=>exchange(url)))).filter(Boolean).length;
if(!reads)process.exit(1);
let writes=0;
if(updates.length){
  const entries=updates.map(([name,ts])=>['u'+name,[ts,device,true]]);
  const iv=randomBytes(12);
  const data=await crypto.subtle.encrypt({name:'AES-GCM',iv},aes,Buffer.from(JSON.stringify(entries)));
  const content=Buffer.concat([iv,Buffer.from(data)]).toString('base64');
  const event={kind:30078,created_at:Math.max(clock+1,Math.floor(Date.now()/1000)),pubkey,tags:[['d',device]],content};
  const id=digest(event);
  event.id=hex(id);
  event.sig=hex(schnorr.sign(id,sk));
  writes=(await Promise.all(relays.map(url=>exchange(url,event)))).filter(Boolean).length;
}
console.log(JSON.stringify({reads,writes,seen:seen.size,uploaded:[...states].filter(([,v])=>v[2]).map(([k])=>k.slice(1))}));
