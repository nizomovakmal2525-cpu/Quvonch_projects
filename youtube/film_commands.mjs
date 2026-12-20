import {ideaStore} from '../docs/library/idea-sync.js';
import {readFileSync} from 'node:fs';
const {sync,complete}=JSON.parse(readFileSync(0,'utf8'));
const memory={getItem:()=>null,setItem:()=>{}};
const store=await ideaStore(complete?sync:'production:'+sync,null,memory);
if(!await store.refresh())throw Error('Studio relay unavailable');
if(complete){
  const idea=store.rows.get(complete);
  if(idea&&['approved','queued'].includes(idea.status))await store.save([{...idea,status:'done'}]);
}else console.log(JSON.stringify([...store.rows.values()]));
