import {topics,keywords} from './idea-topics.js';
export const categories=Object.keys(topics);
// Premise, translation, reveal, reversible experiment, visual proof and fact to verify.
const plots=[
['Doubled Every Minute','har daqiqada ikki baravar ko‘paysa','One becomes a thousand before lunch.','One copy becomes two, then four, then eight. By minute ten you already have 1,024. You try removing one every minute. Starting with just one, that actually works. But start with two and the same plan spirals out of control.','Split one tile repeatedly and overlay the count','Check the starting count and exponential growth'],
['Vanished for One Second Every Minute','har daqiqada bir soniyaga yo‘qolsa','You just lost twenty-four minutes.','Sixty tiny gaps add up to a minute every hour. A camera taking exactly one photo per minute might miss every disappearance. Shift the first photo by half a second and suddenly the entire collection could be empty.','Compare two camera timers against a blinking object','Check sampling intervals and total missing time'],
['Ran Ten Seconds Ahead','o‘n soniya oldinda yursa','You see the result before the decision.','A screen shows you pressing a red button ten seconds from now. You reach for blue instead. The picture immediately changes. So you stop moving. For the first time the prediction shows someone else reaching into the frame.','Split the present and a future timestamp','Distinguish prediction from real time travel'],
['Got Half as Big Every Hour','har soatda ikki baravar kichraysa','Half the size is not half the volume.','Imagine measuring a perfect cube around it. Halve every edge. Eight little cubes now fit inside the original space. After just three rounds you could fit five hundred and twelve copies. But what if the mass stayed exactly the same?','Nest eight small cubes inside a transparent cube','Check geometric scaling and density assumptions'],
['Could Store Every Sound','har bir tovushni saqlasa','Your quietest secret just came back.','You clap once. The recording plays back perfectly. Then a second clap lands on top of the first. Separate recordings would be easy to sort, but you have only one mixed track and no timestamps. Can you tell which voice came first?','Layer colored sound waves and isolate a clap','Check signal mixing and recording limits'],
['Only Existed When You Looked Away','faqat boshqa tomonga qaraganingda mavjud bo‘lsa','Blink and the evidence changes.','You close your eyes and hear a click. A camera catches everything. But the instant you watch the recording, the important frame turns black. Your friend suggests a different test. Leave a pressure sensor behind and read only the numbers.','Switch from a blank camera frame to sensor readings','This is a fictional rule, not quantum mechanics'],
['Traded Places With Its Reflection','o‘z aksi bilan joy almashsa','The writing gives it away.','You mark one side with a tiny letter R. In the mirror it reads backwards. After the swap, the real mark looks backwards too. Turning the object around will not fix every detail. Try matching a left glove to a right hand.','Track the R mark through a mirror','Check mirror symmetry and handedness'],
['Became a Battery','batareyaga aylansa','How long could you keep one light on?','Give it exactly one kilowatt-hour of usable energy. A ten-watt lamp could glow for a hundred hours. Now plug in a thousand-watt heater. The same supply lasts just one hour. The real surprise is what happens when you connect both.','Drain an energy gauge with a lamp and a heater','Verify watt-hours and ignore energy losses only explicitly'],
['Sent a Message From Tomorrow','ertangi kundan xabar yuborsa','The warning contains your own handwriting.','The first message says to stay home. You obey. At midnight a second note asks why you never arrived. You finally compare the dates and spot a detail. The notes came from two different versions of the very same day.','Match two notes and highlight their dates','Label branching timelines as fiction'],
['Cost One Dollar per Second','har soniyasi bir dollar tursa','A dollar sounds cheap until you sleep.','A minute costs sixty dollars. An hour eats through thirty-six hundred. Fall asleep for eight hours and the bill hits twenty-eight thousand eight hundred dollars. Now a friend offers to split it evenly with nine other people, including you among the ten.','Animate a running bill and split it ten ways','Check arithmetic and group size'],
['Became a Tiny Planet','mitti sayyoraga aylansa','Could you walk around it before breakfast?','Imagine a perfectly round world just a hundred meters across. Its equator measures roughly three hundred and fourteen meters. Walking one meter per second would take a little over five minutes. But that assumes something keeps your feet on the ground.','Wrap a measuring tape around a miniature globe','Verify circumference and distinguish size from gravity'],
['Froze Whenever You Spoke','gapirganingda qotib qolsa','One word stops everything in its tracks.','You whisper a single word and the motion stops. A recording of the exact same word does nothing. Then you hum without forming a word. Still nothing. Your friend silently mouths a sentence and suddenly the object freezes again.','Cut between a waveform and a silent mouth','Separate speech, vibration and the fictional trigger'],
['Had a Secret Twin','yashirin egizagi bo‘lsa','Only one of them is real.','Both copies pass every test you try. Then you notice a tiny delay. One reacts a fraction of a second after the other. You film both at a hundred frames per second and count five frames between matching movements.','Step through five frames in slow motion','Check frame rate and the 0.05 second delay'],
['Moved Only Once a Year','yiliga bir marta harakat qilsa','The entire year comes down to one frame.','For months the marker stays still. Then at midnight it jumps exactly one meter. You expect the next jump in another year, but your calendar includes an extra day. Does the rule follow the date or a fixed number of seconds?','Compare calendar pages with a stopwatch','Check leap years versus fixed durations'],
['Could Answer One Question','bitta savolga javob bera olsa','You get one answer. Make it count.','You can ask a yes or no question. Eight identical boxes sit in front of you and only one contains the prize. Asking about a single box is tempting. Asking whether the prize is in the first four cuts the possibilities in half either way.','Divide eight boxes into equal groups','Check binary search under equal probabilities']
];
const aliases={trailer:'camera',movie:'camera',anime:'camera',music:'song',lyrics:'song',album:'song',mv:'song',gaming:'game',games:'game',gameplay:'game',minecraft:'game',football:'ball',soccer:'ball',disappeared:'vanished',vanish:'vanished',disappear:'vanished',stopped:'froze',freeze:'froze',earth:'world',cash:'money',dollar:'money',dollars:'money',twice:'doubled',sunlight:'sun'};
const words=s=>[...new Set((s.toLowerCase().match(/[\p{L}\d]+/gu)||[]).filter(w=>!['the','your','what','if','you','could','a','an','to','of','on','it','was','were','for','in','every'].includes(w)).map(w=>aliases[w]||w))];
function similarity(a,b){
  const common=a.filter(w=>b.includes(w)).length;
  return common/Math.max(1,a.length+b.length-common);
}
export function near(title,rows){
  const tokens=words(title);
  return rows.find(r=>similarity(tokens,words(r.title))>=.78);
}
const clean=s=>s.toLowerCase().replace(/[^\p{L}\d]/gu,'');
const pretty=s=>s.toLowerCase().replace(/\b[a-z]/g,c=>c.toUpperCase());
function infer(text){
  const tags=words(text);
  return categories.map(c=>[c,words(keywords[c]).filter(w=>tags.includes(w)).length]).sort((a,b)=>b[1]-a[1])[0];
}
// Regularized positive/negative word and topic counts, rebuilt from owner feedback and watch data.
function learn(catalog,history,stats){
  const counts=new Map();
  const features=(title,cat)=>[cat,...words(title)];
  function train(title,cat,weight){
    for(const f of features(title,cat)){
      const pair=counts.get(f)||[1,1];
      pair[weight<0?1:0]+=Math.abs(weight);
      counts.set(f,pair);
    }
  }
  for(const r of history){
    if(r.status==='rejected')train(r.title,r.category,-2);
    else if(r.favorite||r.status!=='new')train(r.title,r.category,r.favorite?2:1);
  }
  const videos=stats?.periods['28'].videos||[];
  const mean=videos.reduce((n,r)=>n+r.views,0)/Math.max(1,videos.length);
  for(const r of videos){
    const meta=stats.meta[r.video];
    if(!meta)continue;
    const category=catalog.find(c=>clean(c.title)===clean(meta.title))?.category.name||infer(meta.title)[0];
    const curve=stats.curves[r.video]||[];
    const retention=curve.at(-1)?.[1]??r.averageViewDuration/(meta.seconds||55);
    const weight=Math.log((1+r.views)/(1+mean))+Math.min(1,retention)-.5+Math.tanh(r.subscribersGained-r.subscribersLost);
    train(meta.title,category,weight);
  }
  return (title,cat)=>features(title,cat).reduce((n,f)=>{
    const [p,q]=counts.get(f)||[1,1];
    return n+Math.log(p/q)*(f===cat?2:1);
  },0);
}
const pick=a=>a[Math.floor(Math.random()*a.length)];
export function generate(opt,catalog,history,stats){
  const rank=learn(catalog,history,stats);
  const used=[...catalog,...history,...Object.values(stats?.meta||{})].map(r=>words(r.title));
  const input=opt.seed||'';
  let [inferred,match]=infer(input);
  if(opt.mode==='Trending'&&!match){
    // A public chart entry without classifiable words is a video reference.
    inferred='Yorug‘lik va ko‘rish';match=1;
  }
  const related=opt.mode==='Similar'||opt.mode==='Trending';
  const custom=opt.mode==='Custom';
  const anchor=input.split('/').map(x=>x.trim());
  const pool=opt.category?[opt.category]:topics[opt.origin]?[opt.origin]:(related||custom)&&match?[inferred]:categories;
  const candidates=[];
  for(const category of pool){
    const pairs=custom?[[anchor[0],anchor[1]||anchor[0]],...topics[category].map(([en,uz])=>
      [anchor[0]+' and '+en,(anchor[1]||anchor[0])+' va '+uz])]:topics[category];
    for(const [name,uz] of pairs){
      for(const plot of plots){
        const subject=pretty(name);
        const title='What If '+subject+' '+plot[0]+'?';
        if(title.length>100)continue;
        const tokens=words(title);
        const relatedness=similarity(words(input),tokens);
        const score=(custom&&name===anchor[0]?50:0)+(opt.mode==='Random'?0:rank(title,category))+relatedness*20+Math.random()*2;
        candidates.push({category,subject,uz,plot,title,tokens,score});
      }
    }
  }
  candidates.sort((a,b)=>b.score-a.score);
  const result=[], seen=new Set(), subjects=new Map();
  for(const pass of [0,1]){
    for(const c of candidates){
      if(result.length>=opt.count)return result;
      const {title,subject,category,uz,tokens,plot}=c;
      if(seen.has(title)||(!pass&&(seen.has(plot[0])||(!custom&&subjects.has(subject)))))continue;
      seen.add(title);
      const overlap=used.reduce((m,other)=>Math.max(m,similarity(tokens,other)),0);
      if(overlap>=.78)continue;
      seen.add(plot[0]); subjects.set(subject,true); used.push(tokens);
      const [rule,translation,hook,story,visual,facts]=plot;
      const seconds=opt.seconds;
      const focus=custom?anchor[0]:'';
      const intro=focus?'Here is the twist. Imagine this happening in a story about '+focus+'.':
        pick(['Imagine a world with one strange new rule.','For this experiment, let’s change exactly one thing.','Picture this scene. You get one chance to test a completely impossible idea.']);
      const script=[hook,title,intro,'Watch '+subject.toLowerCase()+' closely. '+story,
        seconds>=55?'Now replay the first moment. There is a clue hiding in the very first change.':'',
        'That is the catch. The rule is imaginary, but the test gives us something we can actually check.',
        pick(['What would you test next? Leave your answer below.','Would you take the risk, or leave everything exactly as it was?','You have one more try. What would you do differently?'])].filter(Boolean).join(' ');
      result.push({id:crypto.randomUUID(),created:Date.now(),status:'new',favorite:false,category,title,
        uz:'Agar '+uz+' '+translation+' nima bo‘lardi?',hook,script,seconds,mode:opt.mode,source:input,link:opt.link||'',
        shots:['0–3s · '+hook,'3–12s · Reveal '+subject+' and the new rule','12–'+(seconds-8)+'s · '+visual,(seconds-8)+'–'+seconds+'s · Replay the reveal and ask the audience'].join('\n'),
        description:title+' '+hook+' Follow this imaginary experiment and spot the twist. '+(focus||''),
        tags:['what if',subject.toLowerCase(),rule.toLowerCase(),'thought experiment','2d animation','shorts'].join(', '),
        hashtags:'#WhatIf #Shorts #2DAnimation',facts,engine:'Mahalliy reja',
        scores:[Math.round(50+40/(1+Math.exp(-c.score/3))),Math.round(100*(1-overlap)),Math.min(95,60+visual.length/2|0),/check|verify/i.test(facts)?75:45]});
    }
  }
  return result;
}
