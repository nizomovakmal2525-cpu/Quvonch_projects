import assert from 'node:assert/strict';
import {generate,categories,near} from '../docs/library/idea-engine.js';
const opt={mode:'Random',count:100,seconds:57};
for(const category of categories){
  const rows=generate({...opt,category},[],[]);
  assert.equal(rows.length,100);
  assert.equal(new Set(rows.map(r=>r.title)).size,100);
  assert.ok(rows.every(r=>r.category===category&&r.title.startsWith('What If ')&&r.uz.startsWith('Agar ')&&r.seconds===57&&r.scores.every(s=>s>=0&&s<=100)));
}
assert.ok(near('What If Your Phone Disappeared?',[{title:'What if your phone vanished?'}]));
const history=generate({...opt,category:categories[0]},[],[]);
const next=generate({...opt,category:categories[0]},[],history.map(r=>({...r,status:'rejected'})));
assert.ok(next.every(r=>!near(r.title,history)));
const custom=generate({...opt,count:1,mode:'Custom',seed:'A robot / Robot'},[],[]);
assert.ok(custom[0].title.includes('Robot'));
console.log('Idea generation, history and categories verified');
