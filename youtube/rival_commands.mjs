import {ideaStore} from '../docs/library/idea-sync.js';
import {readFileSync} from 'node:fs';
const sync=readFileSync(0,'utf8').trim();
const queue=await ideaStore('rivals:'+sync,null,{getItem:()=>null,setItem:()=>{}});
if(!await queue.refresh())process.exit(2);
console.log(JSON.stringify([...queue.rows.values()]));
