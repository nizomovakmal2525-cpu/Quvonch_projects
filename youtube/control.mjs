import {controller} from '../docs/library/automation.mjs';
import {readFileSync} from 'node:fs';
const {sync,init}=JSON.parse(readFileSync(0,'utf8'));
const control=await controller(sync);
let value=await control.read();
if(!value && init)value=await control.set(true,null);
console.log(JSON.stringify(value));
