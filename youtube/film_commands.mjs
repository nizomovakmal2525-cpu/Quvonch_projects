import {ideaStore} from '../docs/library/idea-sync.js';
import {readFileSync} from 'node:fs';
const {sync,complete,envelope}=JSON.parse(readFileSync(0,'utf8'));
// Use the same signature, decryption and conflict checks as a browser outbox.
const event=envelope&&!complete?JSON.parse(envelope):null;
const events=Array.isArray(event)?event:event?[event]:[];
if(events.length>10)throw Error('Too many orders');
let saved=events.length?JSON.stringify({events,pending:events.map(e=>e.id)}):null;
const memory={getItem:()=>saved,setItem:(_,s)=>{saved=s;}};
const store=await ideaStore(complete?sync:'production:'+sync,null,memory);
if(events.some(e=>![...store.rows.values()].some(r=>r.version===e.id)))throw Error('Invalid order');
if(!await store.refresh())throw Error('Studio relay unavailable');
if(complete){
  const idea=store.rows.get(complete);
  if(idea&&['approved','queued'].includes(idea.status))await store.save([{...idea,status:'done'}]);
}else console.log(JSON.stringify([...store.rows.values()]));
