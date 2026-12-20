import {ideaStore} from '../docs/library/idea-sync.js';
import {readFileSync} from 'node:fs';
const {sync,complete,envelope}=JSON.parse(readFileSync(0,'utf8'));
// Use the same signature, decryption and conflict checks as a browser outbox.
const event=envelope&&!complete?JSON.parse(envelope):null;
let saved=event?JSON.stringify({events:[event],pending:[event.id]}):null;
const memory={getItem:()=>saved,setItem:(_,s)=>{saved=s;}};
const store=await ideaStore(complete?sync:'production:'+sync,null,memory);
if(event&&![...store.rows.values()].some(r=>r.version===event.id))throw Error('Invalid order');
if(!await store.refresh())throw Error('Studio relay unavailable');
if(complete){
  const idea=store.rows.get(complete);
  if(idea&&['approved','queued'].includes(idea.status))await store.save([{...idea,status:'done'}]);
}else console.log(JSON.stringify([...store.rows.values()]));
