import assert from 'node:assert/strict';
import {processJob} from '../youtube/gemini.mjs';
const fake=()=>({rows:new Map(),async save(items){for(const r of items)this.rows.set(r.id,r);return true;}});
const queue=fake(), ideas=fake(), receipts=new Set();
const claim=async id=>{if(receipts.has(id))return false;receipts.add(id);return true;};
const job={id:'request',status:'waiting',count:6,seconds:55,mode:'Smart AI',exclusions:[],
  plans:Array.from({length:6},(_,i)=>({title:'What If '+i+'?',category:'Space',scores:[70,80,80,70]}))};
let calls=0;
const generate=async(j,plans)=>{
  calls++;
  return plans.map(p=>({...p,uz:'Agar Oy?',hook:'Example',script:'English '.repeat(120),
    shots:'Storyboard',description:'Science',tags:'space',hashtags:'#space',facts:'Check'}));
};
await queue.save([job]);
await processJob(job,queue,ideas,claim,generate);
assert.equal(ideas.rows.size,6);
assert.equal(queue.rows.get(job.id).status,'done');
assert.equal(calls,2);
await processJob(job,fake(),ideas,claim,generate);
assert.equal(calls,2);
const failed={...job,id:'failed'};
await queue.save([failed]);
await assert.rejects(processJob(failed,queue,ideas,claim,async()=>{throw Error('quota');}));
assert.equal(queue.rows.get('failed').reason,'quota');
console.log('Batch size, replay protection and quota errors verified.');
