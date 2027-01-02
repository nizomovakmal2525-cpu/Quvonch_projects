import {ideaStore} from './idea-sync.js?v=3';
import {generate,categories} from './idea-engine.js';
import {loadStats} from './analytics.js?v=2';
import {media} from './film-media.js?v=10';
const looks={scale:['Kosmik masshtab','Sayyoralar va orbitalar'],stick:['Qahramon','Astra bilan sayohat'],micro:['Mikroskop','Hujayralar va mikroolam'],blueprint:['Texnik chizma','Mexanizm va energiya'],wave:['To‘lqinlar','Tovush va fizika']};
const emotions={curious:'Qiziqish',surprised:'Hayrat',afraid:'Qo‘rquv',sad:'G‘amginlik',determined:'Qat’iyat',happy:'Quvonch',relieved:'Yengillik',calm:'Xotirjamlik'};
const arcs={
  auto:['Gemini tanlasin','Mavzuga mos hikoya tuzilmasi tanlanadi.'],
  science:['Ilmiy tajriba','Natija → tajriba → sabab → oqibat → javob'],
  mystery:['Sirli voqea','Sir → dalil → taxmin → qarama-qarshilik → yechim'],
  tale:['Qahramonli hikoya','Qoida → maqsad → xavf → tanlov → kutilmagan yakun']
};
const defaults={story:'auto',mix:'',style:'auto',seconds:55,language:'en',ratio:'9:16',quality:1080,fps:30,category:'',publish:'library',
  review:true,music:true,effects:true,subtitles:true,captionStyle:"dynamic",cameraMode:"auto",acting:"auto",soundProfile:"balanced"};
const node=(tag,text='',cls='')=>Object.assign(document.createElement(tag),{textContent:text,className:cls});
const uuid=()=>crypto.randomUUID();
const button=(text,fn,cls='')=>Object.assign(node('button',text,cls),{onclick:fn,type:'button'});
const fmt=n=>Number(n).toLocaleString('uz-UZ',{maximumFractionDigits:1});
const states={queued:'Navbatda',working:'Jarayonda',review:'Tasdiqlash',paused:'Pauzada',ready:'Tayyor',error:'Xato',cancelled:'Bekor qilingan'};
const labels={title:'Sarlavha',script:'Ssenariy',uz:'O‘zbekcha nomi',description:'Tavsif',tags:'Teglar'};
const cameraNames={pull:'Uzoqlashish',tilt:'Vertikal siljish',follow:'Kuzatish',crane:'Ko‘tarilish',drift:'Siljish',push:'Yaqinlashish',track:'Kuzatish',steady:'Barqaror',pan:'Panorama',grid:'Kataklar',zoom:'Masshtab'};
const cueNames={wind:'Shamol',leaf:'Barglar shitiri',rain:'Yomg‘ir',thunder:'Momaqaldiroq',river:'Daryo',wave:'Dengiz to‘lqini',drop:'Tomchi',bird:'Qush sayrashi',foot:'Qadamlar',paper:'Qog‘oz',tick:'Soat',pulse:'Yurak urishi',impact:'Zarba',air:'Havo oqimi',rise:'Ko‘tarilish',quiet:'Sukunat'};
const moods={bulletin:"QV News · 120 BPM",wonder:'Kashfiyot',tension:'Taranglik',playful:'Quvnoq',calm:'Sokin'};
export function directorPanel(d,camera,sound){
  const box=node('details','','director47');
  const summary=node('summary','AI Director · '+d.timeline.length+' sahna');
  summary.append(node('b',d.score+' / 100'));
  box.append(summary);
  const stats=node('div','','directorStats');
  for(const [key,label,max] of [['visual','Kadrlar',35],['hook','Kirish',20],['pace','Sur’at',25],['variety','Xilma-xillik',20]]){
    const stat=node('div',label);
    stat.append(node('strong',d.scores[key]+' / '+max));
    stats.append(stat);
  }
  const warnings=d.risks.length?'Qayta ko‘rish tavsiya etiladi · '+d.risks.map(i=>i+1).join(', '):'Sur’at bo‘yicha ogohlantirish yo‘q';
  box.append(stats,node('p','Musiqa · '+(moods[d.mood]||'O‘chiq')+'  /  Qayta ishlash · '+d.repairs),
    node('p',warnings),node('p','Kirish va qiziqish bahosi AI taxmini. Haqiqiy ko‘rishlar YouTube Analytics bo‘limida.'));
  const list=node('ol','','directorTimeline');
  d.timeline.forEach((shot,i)=>{
    const item=node('li');
    const time=Math.floor(shot.at);
    const clock=Math.floor(time/60)+':'+String(time%60).padStart(2,'0');
    item.append(node('time',clock),node('b',shot.label),node('span',shot.seconds+' s'));
    item.append(node('span',(cameraNames[camera?.[i]?.move||shot.camera]||'Kamera')+' · '+(cueNames[sound?.events?.[i]?.kind||shot.cue]||'Effekt o‘chiq')));
    if(d.risks.includes(i))item.className='directorRisk';
    list.append(item);
  });
  box.append(list);
  return box;
}

const form=`
<div class="filmLine"><b>Yangi video</b><button type="button" id="filmReset">Quvonch Standard</button></div>
<label>Manba<select name="mode"><option value="auto">Smart AI · Avtomatik</option><option value="ideas">AI g‘oyalardan tanlash</option><option value="topic">O‘z mavzum</option><option value="script">Tayyor ssenariy</option></select></label>
<label hidden>Mavzu<textarea name="topic" rows="2" maxlength="350"></textarea></label>
<label hidden>Ssenariy<textarea name="script" rows="5" maxlength="3000"></textarea></label>
<div id="filmIdeas" hidden></div>
<label>Kategoriya<select name="category"><option value="">AI tanlasin</option></select></label>
<div class="storyScene" id="storyPanel">
<label>AI ssenariy · 4.9.1<select name="story" aria-describedby="storyGuide"></select></label>
<p id="storyGuide"></p><small id="storyLength"></small></div>
<div class="filmLooks">
<div class="filmLine"><b>Animatsiya</b><button type="button" id="seeMethods" hidden>Usullar · 77</button></div>
<label>Uslub<select name="style"><option value="auto">✦ Gemini tanlasin</option><option value="classic">Quvonch Classic</option></select></label>
<input type="hidden" name="mix"><div id="lookCards"></div>
<video id="lookDemo" muted loop playsinline hidden aria-label="Uslub namunasi"></video>
<p id="lookCaption"></p>
<div id="directorInfo" class="director47" hidden><b>✦ AI Director · 4.7</b>
<p>Har bir sahna uchun kamera va ovoz tanlanadi. Kadrlar Bella’dan oldin tekshiriladi. Kerak bo‘lsa, sahna bir marta qayta chiziladi.</p>
<p>Tayyor videoning bahosi va sahnalar jadvali navbatda ko‘rinadi.</p></div>
</div>
<div class="filmLine"><button id="filmShort" type="button">Shorts · ≈55 s</button><button id="filmLong" type="button">Uzun · ≈3 daqiqa</button></div>
<div class="filmGrid">
<label>Soni<input type="number" name="count" min="1" max="100" value="1" required></label>
<label>Taxminiy soniyalar<input type="number" name="seconds" min="15" max="59" required></label>
<small>Video Bella ovozining tabiiy davomiyligiga moslanadi.</small>
<label>Til<select name="language"><option value="en">English</option><option value="uz">O‘zbekcha</option><option value="ru">Русский</option></select></label>
<label>Format<select name="ratio"><option>9:16</option><option value="16:9">16:9 · 180 s gacha</option><option>1:1</option></select></label>
<label>Sifat<select name="quality"><option value="1080">1080p</option><option value="720">720p</option></select></label>
<label>Kadr/soniya<select name="fps"><option>24</option><option>30</option><option>60</option></select></label>
</div>
<label>Kamera va rejissyorlik · 4.9.4<select name="cameraMode">
<option value="auto">Avtomatik</option>
<option value="gentle">Sokin</option>
<option value="cinema">Kinematik</option>
<option value="native">Uslubning asl kamerasi</option>
</select></label>
<small id="cameraGuide"></small>
<div id="actingSettings">
<label>Personajlar va hissiyotlar · 4.9.5<select name="acting">
<option value="auto">Avtomatik</option>
<option value="soft">Mayin</option>
<option value="expressive">Ifodali</option>
<option value="native">Asl mimika</option>
</select></label>
<small>Rasmli kitob (09), Astra va klassik uslubdagi yuzli qahramonlar uchun. Ssenariyni tasdiqlashda har bir sahna hissiyotini tanlashingiz mumkin.</small>
</div>
<div class="filmChecks"><label><input type="checkbox" name="subtitles">Subtitr</label><label><input type="checkbox" name="music">Musiqa</label><label><input type="checkbox" name="effects">Effektlar</label></div>
<div id="soundSettings">
<label>Ovoz effektlari · 4.9.6<select name="soundProfile">
<option value="gentle">Mayin</option>
<option value="balanced">Muvozanatli</option>
<option value="cinema">Kinematik</option>
<option value="native">Uslubning asl effektlari</option>
</select></label>
<small id="soundGuide"></small>
</div>
<div id="captionSettings">
<label>Subtitr uslubi<select name="captionStyle">
<option value="dynamic">Oltin · katta harflar</option>
<option value="mint">Yalpiz · tabiiy yozuv</option>
<option value="native">Asl uslub</option>
</select></label>
<div id="captionPreview" aria-hidden="true"><span>What</span> <span>if</span> <span>time</span> <span>stopped?</span></div>
</div>
<label>Tayyor bo‘lganda<select name="publish"><option value="library">Faqat kutubxonaga</option><option value="review">Tasdiqlasam YouTube navbatiga</option><option value="auto">Avto yuklash navbatiga</option></select></label>
<label class="filmReview"><input type="checkbox" name="review">Bella’dan oldin ssenariyni tasdiqlayman</label>
<p id="filmEstimate"></p>
<button class="filmPrimary" id="filmCreate">Navbatga qo‘shish</button>
<button type="button" id="filmSave">Sozlamalarimni saqlash</button>
<p>Gemini mavzu va matndan sahnalar tuzadi. Vibi matnni Bella ovozida o‘qiydi. 10 ta tugmasi saqlangan sozlamalar bilan Smart AI’ni ishlatadi.</p>`;

export async function setup(vault,catalog,refresh){
  const guest=!!vault.reader,load=await media(vault);
  const {methods,gallery,studioStyles}=await import('./methods.js?v=52');
  const rows=await methods.catch(()=>[]);
  const names=Object.fromEntries(rows.map(m=>[m.id,m.uz]));
  const methodName=(style,mix)=>style==='opMix'?mix.split(',').map(id=>names[id]).join(' → '):
    style==='opAuto'?'Gemini 77 usuldan tanlaydi':names[style];
  const dialog=node('dialog','','filmDialog');
  dialog.id='production';
  dialog.setAttribute('aria-label','Video yaratish');
  dialog.innerHTML=`<div class="storyHead"><div class="filmTop"><div><small>QUVONCH STUDIO / 4.9.2</small><h2>${guest?'Video navbati':'Video yaratish'}</h2></div><button id="filmClose" aria-label="Yopish">×</button></div>
    ${guest?'':'<div role="navigation" class="storyNav" aria-label="Video yaratish bo‘limlari"><button data-go="form">Mavzu</button><button data-go="#storyPanel">Ssenariy</button><button data-go=".filmLooks">Animatsiya</button><button data-go="#filmShort">Format</button><button data-go=".filmBody section">Navbat</button></div>'}</div>
    <div class="filmNotice" role="status"></div>
    <div class="filmBody">${guest?'':'<form>'+form+'</form>'}
    <section><div class="filmLine"><b>Ishlar navbati</b><button id="filmRefresh">↻ Yangilash</button></div>
    <p id="filmBalance"></p><p>GitHub Actions har 10 daqiqada tekshiradi. Kechikish mumkin. Pauza va bekor qilish bosqichlar orasida ishlaydi.</p>
    <div id="filmFilters"></div><div id="filmQueue"></div></section></div>`;
  document.body.append(dialog);
  const $=s=>dialog.querySelector(s),f=$('form'),input=k=>f.elements.namedItem(k);
  let state={rows:[],jobs:{}},store,ideas,stats,connecting,locked=false,filter='all',editId,dirty=false;
  const msg=text=>$('.filmNotice').textContent=text;
  for(const b of dialog.querySelectorAll('[data-go]')){
    b.onclick=()=>$(b.dataset.go).scrollIntoView({block:'start'});
  }
  const pref=()=>({...defaults,...store?.rows.get('preferences')?.settings});
  function fill(settings){
    if(rows.length)input('style').querySelector('[value="opMix"]').disabled=!settings.mix;
    for(const [k,v] of Object.entries(settings)){
      if(typeof v==='boolean')input(k).checked=v;
      else input(k).value=v;
    }
    estimate();
  }
  const settings=()=>Object.fromEntries(Object.entries(defaults).map(([k,v])=>
    [k,typeof v==='boolean'?input(k).checked:typeof v==='number'?Number(input(k).value):input(k).value]));
  const selected=()=>[...$('#filmIdeas').querySelectorAll(':checked')].map(box=>ideas.rows.get(box.value));
  const price=n=>fmt(n*(state.rate||1));
  function estimate(){
    if(guest)return;
    $('#cameraGuide').textContent={
      auto:'Kirish va yakunda faolroq, izoh paytida yengil harakat.',
      gentle:'Kichik, ravon harakatlar. Tafsilotlarni kuzatish uchun.',
      cinema:'Yorqinroq yaqinlashish, panorama va obyektni kuzatish. Harakat tayanch so‘zga moslanadi.',
      native:'Tanlangan uslubning dastlabki kamera harakati saqlanadi.'
    }[input('cameraMode').value];
    $('#soundSettings').hidden=!input('effects').checked;
    $('#soundGuide').textContent=input('soundProfile').value==='native'?
      'Uslubning avvalgi ovoz effektlari saqlanadi.':
      'Bella gapirganda fon pasayadi. Ssenariyni tasdiqlashda har bir sahnaga alohida effekt tanlang.';
    $('#captionSettings').hidden=!input('subtitles').checked;
    const caption=input('captionStyle').value;
    $('#captionPreview').hidden=caption==='native';
    $('#captionPreview').dataset.style=caption;
    const wide=input('ratio').value==='16:9';
    input('seconds').max=wide?180:59;
    $('#filmShort').classList.toggle('current',input('ratio').value==='9:16');
    $('#filmLong').classList.toggle('current',wide);
    const key=input('style').value;
    $('#actingSettings').hidden=!['auto','classic','stick','op09','opAuto','opMix'].includes(key);
    const mix=input('mix').value.split(',');
    $('#directorInfo').hidden=!(studioStyles.has(key)||key==='opMix'&&mix.every(id=>studioStyles.has(id)));
    const demo=$('#lookDemo');
    for(const item of $('#lookCards').children)item.setAttribute('aria-pressed',item.dataset.key===key);
    demo.hidden=!looks[key];
    if(looks[key]&&dialog.open){
      if(demo.dataset.key!==key){
        demo.dataset.key=key;
        demo.src='style-clips/'+key+'.webm';
      }
      demo.muted=true;
      demo.play().catch(()=>{demo.controls=true;});
    }else demo.pause();
    const title=methodName(key,input('mix').value);
    $('#lookCaption').textContent=title?(studioStyles.has(key)?'✦ Studio · '+title+' · Har bir gap uchun alohida chizma.':title)+' · Ovozdan oldin kadrlar tekshiriladi.':looks[key]?looks[key][1]+' · 3 s namuna':key==='auto'?'Gemini mavzuga mos uslubni tanlaydi. Namuna uchun uslubni bosing.':'Avvalgi animatsiya uslubi';
    if(key==='op12')$('#lookCaption').textContent='Shahar eskizi · Avval siyoh chiziqlari, keyin akvarel. Subtitrlar qo‘lyozma uslubida.';
    if(key==='op11')$('#lookCaption').textContent='Impasto · Qalin bo‘yoq izlari, yorug‘lik va soya. Tungi shahar va dengiz manzaralariga mos.';
    if(key==='op10')$('#lookCaption').textContent='Akvarel · Manzara qog‘ozda mo‘yqalam bilan chiziladi. Qo‘lyozma izohlar saqlanadi, pastki subtitrlarni o‘chirish mumkin.';
    if(key==='op09')$('#lookCaption').textContent='Rasmli kitob · Qalam chizmalari, akvarel va musiqa. Subtitrlar tanlansa, hikoya sahifada yoziladi.';
    if(key==='op08')$('#lookCaption').textContent='QV News · Efir rejasi, raqamlar va xulosa. Subtitrni tanlasangiz, alohida SRT faylini navbatdan olasiz.';
    const mode=input('mode').value;
    const seconds=+input('seconds').value,manual=mode==='script',news=key==='op08';
    input('story').disabled=manual||news;
    $('#storyGuide').textContent=manual?'Tayyor matn saqlanadi. Gemini unga mos sahnalar tuzadi.':
      news?'QV News ilmiy tajriba rejasidan foydalanadi.':arcs[input('story').value][1];
    const words=Math.min(460,Math.round(seconds*(input('language').value==='en'?2.75:2.18)));
    $('#storyLength').textContent=Math.max(5,Math.ceil(seconds/5))+' sahna · '+(manual?input('script').value.trim().split(/\s+/).filter(Boolean).length:'≈ '+words)+' so‘z';

    input('topic').parentNode.hidden=!['topic','script'].includes(mode);
    input('script').parentNode.hidden=mode!=='script';
    input('topic').required=!input('topic').parentNode.hidden;
    input('script').required=mode==='script';
    $('#filmIdeas').hidden=mode!=='ideas';
    input('count').disabled=['ideas','script'].includes(mode);
    if(input('count').disabled)input('count').value=mode==='script'?1:selected().length;
    else if(input('count').value==='0')input('count').value=1;
    const n=Number(input('count').value);
    const chars=mode==='script'?input('script').value.length:n*settings().seconds*13;
    $('#filmEstimate').textContent='Bella · ≈ '+price(chars)+' kredit / '+n+' ta. '+
      (settings().review?'Tasdiqqacha ovoz xarajati yo‘q.':'Tasdiqsiz kredit sarflanadi!');
  }
  function showIdeas(){
    const list=$('#filmIdeas');
    list.replaceChildren();
    const used=new Set([...store.rows.values()].filter(r=>r.action!=='cancel').map(r=>r.ideaId));
    for(const idea of ideas.rows.values()){
      if(!idea.title||!['new','favorite','approved','queued'].includes(idea.status)||used.has(idea.id))continue;
      const l=node('label');
      l.append(Object.assign(node('input'),{type:'checkbox',value:idea.id}),node('span',idea.title));
      list.append(l);
    }
    if(!list.childElementCount)list.textContent='AI G‘oyalar bo‘limida yangi g‘oya saqlang.';
  }
  let restoring;
  function restoreOrders(){
    return restoring??=ideaStore('production:'+vault.sync).catch(err=>{restoring=null;throw err;});
  }
  const offline='Buyurtma qurilmada saqlandi. Aloqa tiklanganda avtomatik yuboriladi. Sahifani ochiq qoldiring.';
  function delivery(ok){
    if(!ok)msg(offline);
    else if($('.filmNotice').textContent===offline)msg('Buyurtma yuborildi. Server tasdig‘i kutilmoqda.');
  }
  async function retryPending(){
    if(guest||locked||document.hidden||!navigator.onLine)return;
    const queue=await restoreOrders();
    if(!queue.waiting())return;
    await guard(async()=>{
      await queue.refresh();
      delivery(!queue.waiting());
      if(dialog.open)draw();
    });
  }
  async function connect(){
    if(guest)return;
    if(!connecting)connecting=(async()=>{
      [store,ideas]=await Promise.all([restoreOrders(),ideaStore(vault.sync)]);
      const [ok,,data]=await Promise.all([store.refresh(),ideas.refresh(),loadStats(vault.sync).catch(()=>null)]);
      stats=data;
      showIdeas();
      if(!dirty)fill(pref());
      if(!ok&&store.waiting())delivery(false);
    })().catch(e=>{connecting=null;throw e;});
    return connecting;
  }
  async function guard(fn){
    if(locked)return;
    locked=true;
    dialog.setAttribute('aria-busy','true');
    try{await fn();}
    catch(e){msg(e.name==='InputError'?e.message:'Amal bajarilmadi. Yangilab qayta urinib ko‘ring.');}
    finally{locked=false;dialog.removeAttribute('aria-busy');}
  }
  function reject(message){throw Object.assign(Error(message),{name:'InputError'});}
  async function send(batch){
    if(guest||!batch.length)return;
    msg('Saqlanmoqda…');
    const ok=await store.save(batch);
    msg(ok?'Yuborildi · '+batch.length+' ta. Server tasdig‘i kutilmoqda.':offline);
    editId=null;
    draw();
    return ok;
  }
  async function create(ten){
    await connect();
    const s=ten?pref():settings(),mode=ten?'auto':input('mode').value;
    const n=ten?10:Number(input('count').value);
    if(!Number.isInteger(n)||n<1||n>100)reject('1–100 ta video tanlang.');
    const previous=[...store.rows.values()].filter(r=>r.topic).map(r=>({title:r.topic,category:r.category}));
    const batch=mode==='ideas'?selected():mode==='auto'?generate({mode:'Smart AI',count:n,...s},
      catalog(),[...ideas.rows.values()].filter(x=>x.title).concat(previous),stats):[];
    const group=uuid(),created=Date.now();
    if(!s.review&&state.balance!=null&&state.balance<=0)reject('Vibi krediti yetarli emas.');
    if(mode==='script'&&(input('script').value.trim().split(/\s+/).length/s.seconds<1.3||input('script').value.trim().split(/\s+/).length/s.seconds>3.05))reject('Matnni '+Math.ceil(s.seconds*1.3)+'–'+Math.floor(s.seconds*3.05)+' so‘zga moslang.');
    const rows=Array.from({length:n},(_,i)=>{
      const item=batch[i];
      const topic=mode==='auto'?item?.title||'Original science experiment '+(i+1):mode==='ideas'?item.title:input('topic').value.trim();
      const script=mode==='script'?input('script').value.trim():mode==='ideas'?item.script:'';
      if(!topic||mode==='script'&&!script)reject('Mavzu va matnni tekshiring.');
      return {id:uuid(),group,created,priority:created+i,action:'start',mode,topic,script,variation:(i+1)+'/'+n,
        settings:s,category:s.category||item?.category||'',ideaId:mode==='ideas'?item.id:undefined};
    });
    filter='all';
    await send(rows);
    showIdeas();estimate();
  }
  function change(j,action,extra={}){
    const c=store.rows.get(j.id);
    if(!c||c.version!==j.version)reject('Navbat yangilangan. Qaytadan oching.');
    return {...c,action,...extra};
  }
  function editor(j,card){
    const form=node('div','','filmEdit'),p=structuredClone(j.plan);
    const total=node('p'),save=button('Tasdiqlash va yaratish',()=>guard(()=>send([change(j,'approve',{plan:p})])),'filmPrimary');
    const lines=p.script.split('\n'),times=[],seconds=j.settings.seconds;
    const structured=!!p.arc&&lines.length===p.scenes.length;
    const note=node('p',p.editorNote);
    function update(){
      const counts=lines.map(x=>x.trim().split(/\s+/).filter(Boolean).length);
      const words=structured?counts.reduce((a,b)=>a+b,0):p.script.trim().split(/\s+/).filter(Boolean).length;
      const min=Math.ceil(seconds*1.3),max=Math.floor(seconds*3.05);
      let at=0;
      times.forEach((t,i)=>{
        const start=at;at+=counts[i];
        t.textContent='≈ '+Math.round(start*seconds/(words||1))+'–'+Math.round(at*seconds/(words||1))+' s';
      });
      const error=structured&&counts.includes(0)?'Bo‘sh sahnani to‘ldiring.':
        words<min||words>max?'Matn '+min+'–'+max+' so‘z bo‘lishi kerak.':
        p.script.length>3000?'Matn 3000 belgidan oshdi.':
        p.scenes.some(x=>!x.label.trim()||structured&&!x.visual.trim())?'Sahna nomi va tasvirini to‘ldiring.':'';
      save.disabled=!!error;
      total.textContent=words+' so‘z · Bella ≈ '+price(p.script.length)+' kredit. '+error;
      total.className=error?'storyError':'';
      if(structured&&JSON.stringify(p)!==JSON.stringify(j.plan)){
        note.textContent='Tahrirlangan nusxa. Gemini xulosasi dastlabki matnga tegishli.';
      }
    }
    function field(parent,title,value,rows,set){
      const l=node('label',title),a=node(rows?'textarea':'input');
      a.value=value;
      if(rows)a.rows=rows;
      a.oninput=()=>{set(a.value);update();};
      l.append(a);parent.append(l);
      return a;
    }
    if(structured)form.append(node('b',arcs[p.arc][0]+' · '+p.scenes.length+' sahna'),note);
    for(const [k,text] of Object.entries(labels)){
      if(structured&&k==='script')continue;
      field(form,text,p[k],k==='script'?7:2,v=>p[k]=v);
    }
    for(const [i,scene] of p.scenes.entries()){
      const box=structured?node('div','','storyScene'):form;
      if(structured){
        const head=node('div','','filmLine'),time=node('small');
        times.push(time);
        head.append(node('strong',(i+1)+' · '+scene.beat),time);
        box.append(head);
        const cue=node('select'),cueLabel=node('label','Tayanch so‘z · harakat urg‘usi');
        function choices(){
          const words=[...new Set(lines[i].trim().split(/\s+/).filter(Boolean))];
          const selected=words.find(w=>w.toLowerCase().replace(/[^\p{L}\d]/gu,'')===scene.cueWord?.toLowerCase().replace(/[^\p{L}\d]/gu,''));
          cue.replaceChildren(new Option('Avtomatik',''),...words.map(w=>new Option(w,w)));
          cue.value=selected||'';
        }
        choices();
        cue.onchange=()=>{scene.cueWord=cue.value;update();};
        cueLabel.append(cue);
        field(box,'Bella matni',lines[i],3,v=>{
          lines[i]=v.replace(/[\r\n]+/g,' ');p.script=lines.join('\n');choices();
        });
        box.append(cueLabel);
        field(box,'Kadrda',scene.visual,2,v=>scene.visual=v).maxLength=160;
        form.append(box);
      }
      if(['classic','stick','op09','opMix'].includes(j.selectedStyle||j.settings.style)&&j.settings.acting!=='native'){
        const label=node('label','Qahramon hissiyoti'),choice=node('select');
        choice.add(new Option('Avtomatik',''));
        for(const [key,name] of Object.entries(emotions))choice.add(new Option(name,key));
        choice.value=scene.emotion||'';
        choice.onchange=()=>{
          if(choice.value)scene.emotion=choice.value;
          else delete scene.emotion;
          update();
        };
        label.append(choice);box.append(label);
      }
      if(j.settings.effects&&j.settings.soundProfile!=='native'){
        const label=node('label','Ovoz effekti'),choice=node('select');
        choice.add(new Option('Avtomatik',''));
        for(const [key,name] of Object.entries(cueNames))choice.add(new Option(name,key));
        choice.value=scene.sound||'';
        choice.onchange=()=>{
          if(choice.value)scene.sound=choice.value;
          else delete scene.sound;
          update();
        };
        label.append(choice);box.append(label);
      }
      field(box,structured?'Sahna nomi':(i+1)+' · '+scene.symbol+' '+scene.motion,scene.label,0,v=>scene.label=v).maxLength=70;
    }
    const footer=node('div','','storyFooter');
    footer.append(total,save,button('Yopish',()=>{editId=null;draw();}));
    form.append(footer);card.append(form);update();
    form.scrollIntoView({block:'start'});
  }
  function draw(){
    if(editId)return;
    $('#filmBalance').textContent=guest?'Domenus · Faqat ko‘rish':state.balance==null?'Bella · Balans kutilmoqda':
      'Vibi · '+fmt(state.balance)+' kredit  /  Bella ≈ '+fmt((state.rate||1)*100)+' kredit / 100 belgi';
    estimate();
    const list=$('#filmQueue'),tabs=$('#filmFilters');
    list.replaceChildren();tabs.replaceChildren();
    const jobs={...state.jobs};
    if(store)for(const c of store.rows.values()){
      if(!c.topic)continue;
      const j=jobs[c.id];
      if(!j||j.changed<c.changed){
        const status=({pause:'paused',cancel:'cancelled',release:'ready'})[c.action]||'queued';
        jobs[c.id]={...c,status,stage:store.waiting(c.version)?'Qurilmada saqlandi · yuborish kutilmoqda':'Server tasdig‘i kutilmoqda',title:j?.title||c.topic,progress:j?.progress||0};
      }
    }
    const items=Object.values(jobs).sort((a,b)=>(a.priority<0||b.priority<0?a.priority-b.priority:b.created-a.created||a.priority-b.priority));
    const filtered=items.filter(j=>filter==='all'||j.status===filter);
    for(const [key,label] of Object.entries({all:'Hammasi',...states})){
      const n=key==='all'?items.length:items.filter(j=>j.status===key).length;
      if(n||key===filter)tabs.append(button(label+' '+n,()=>{filter=key;draw();},key===filter?'current':''));
    }
    const groups=new Set();
    if(!filtered.length)list.append(node('div',guest?'Hozircha video yo‘q':'Mavzu tanlang yoki Smart AI bilan boshlang. Ssenariylar shu yerda chiqadi.','filmEmpty'));
    for(const j of filtered){
      const card=node('article','','filmItem '+j.status);
      const row=state.rows.find(v=>v.id===j.id);
      const controls=node('div','','filmControls');
      card.append(node('small',new Date(j.created).toLocaleString('uz-UZ',{timeZone:'Asia/Tashkent'})+' · '+states[j.status]),
        node('h3',j.title),Object.assign(node('progress'),{value:j.progress,max:100}),node('p',j.stage+' · '+j.progress+'%'));
      const style=row?.style||j.selectedStyle||j.plan?.style||j.settings?.style;
      const title=methodName(style,j.settings?.mix||row?.methods?.join(',')||'');
      if(title)card.append(node('small',title+' · '+(row?.ratio||j.settings?.ratio||'')));
      if(looks[style])card.append(node('small',looks[style][0]+' · '+(row?.ratio||j.settings?.ratio||'')));
      if(j.plan?.arc)card.append(node('small',arcs[j.plan.arc][0]+' · '+j.plan.scenes.length+' sahna'));
      if(row?.quality){
        const q=row.quality;
        card.append(node('p',q.frames+' kadr tekshirildi · '+(q.total?q.total+' ta ogohlantirish':'Muammo topilmadi')));
        if(q.held&&!guest&&!row.eligible)card.append(node('p','Kadr nazoratida muammo aniqlandi. Videoni ochib tekshiring.','storyError'));
      }
      const report=row?.director||j.director;
      if(report?.timeline?.length&&report.scores)card.append(directorPanel(report,(row?.wordSync||j.wordSync)?.camera,(row?.wordSync||j.wordSync)?.sound));
      if(row&&!guest&&report?.srt)controls.append(button('↓ Subtitr · SRT',()=>{
        const a=node('a'),url=URL.createObjectURL(new Blob([report.srt],{type:'application/x-subrip;charset=utf-8'}));
        a.href=url;a.download='QV-'+j.id+'.srt';a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);
      }));
      if(row)controls.append(button('▷ Tomosha qilish',async()=>{
        dialog.close();await refresh();location.hash=encodeURIComponent(row.src);window.onhashchange();
      }));
      if(!guest&&store&&store.rows.get(j.id)?.version===j.version){
        const act=(label,action,extra)=>controls.append(button(label,()=>guard(()=>send([change(j,action,extra)]))));
        if(j.estimate)card.append(node('p',j.cost!=null?'Bella · '+fmt(j.cost)+' kredit':'Bella · ≈ '+fmt(j.estimate)+' kredit'));
        if(row?.publishMode==='review'&&!row.eligible){
          if(row.quality?.held)controls.append(button('Tekshirdim · YouTube navbatiga qo‘shish',()=>{
            if(confirm('Kadr nazoratida muammo topilgan. Videoni tekshirdingizmi va YouTube navbatiga qo‘shasizmi?'))
              guard(()=>send([change(j,'release')]));
          }));
          else act('YouTube navbatiga qo‘shish','release');
        }
        if(row)card.append(node('p',row.eligible?'Avto yuklashga ruxsat berilgan':'Faqat kutubxonada'));
        if(j.status==='review'||j.status==='error'&&j.plan&&!j.requested){
          controls.append(button('Ko‘rish va tahrirlash',()=>{if(!editId){editId=j.id;editor(j,card);}},'filmPrimary'));
          const batch=items.filter(x=>x.group===j.group&&x.status==='review');
          if(batch.length>1&&!groups.has(j.group)){
            groups.add(j.group);
            const cost=fmt(batch.reduce((n,x)=>n+x.estimate,0));
            controls.append(button(batch.length+' tasini tasdiqlash · ≈ '+cost,()=>guard(()=>
              send(batch.map(x=>change(x,'approve',{plan:x.plan}))))));
          }
        }
        if(['review','error'].includes(j.status)&&!j.requested)act('Qayta yaratish','regenerate');
        if(j.status==='error')act('Qayta urinish','retry');
        if(j.status==='paused')act('Davom etish','resume');
        if(['queued','working'].includes(j.status)){
          act('Pauza','pause');
          act('↑ Oldinga','sort',{priority:-Date.now()});
        }
        if(!['ready','cancelled'].includes(j.status))act('Bekor qilish','cancel');
      }
      card.append(controls);list.append(card);
    }
  }
  async function update(force){
    state=await load();
    if(force&&store){
      await Promise.all([store.refresh(),ideas.refresh()]);
      showIdeas();
      delivery(!store.waiting());
    }
    if(state.offline)msg('Server holati olinmadi. Keyinroq yangilang.');
    draw();
  }
  function selectMethod(key,mix){
    const option=input('style').querySelector('[value="opMix"]');
    option.disabled=!mix;
    input('mix').value=mix;
    input('style').value=key;
    dirty=true;
    estimate();
  }
  function open(ten,selection){
    guard(async()=>{
      document.getElementById('player').pause();
      dialog.showModal();
      if(selection)selectMethod(...selection);
      msg('Navbat ochilmoqda…');
      await Promise.all([connect(),update(false)]);
      if(!guest&&ten){await create(true);$('#filmQueue').scrollTop=0;}
      else{if(store?.waiting())delivery(false);else if(!state.offline)msg('');draw();}
    });
  }
  if(!guest){
    for(const [key,[title]] of Object.entries(looks)){
      input('style').add(new Option(title,key));
      const item=button(title,()=>{input('style').value=key;dirty=true;estimate();});
      item.dataset.key=key;
      item.setAttribute('aria-pressed','false');
      $('#lookCards').append(item);
    }
    if(rows.length){
      input('style').add(new Option('✦ Gemini · 77 usul','opAuto'));
      input('style').add(new Option('Aralash · Usullar bo‘limida tanlang','opMix'));
      for(const m of rows)input('style').add(new Option((studioStyles.has(m.id)?'✦ ':'')+'#'+m.num+' '+m.uz,m.id));
    }
    for(const [id,ratio,seconds] of [['filmShort','9:16',55],['filmLong','16:9',180]]){
      $('#'+id).onclick=()=>{input('ratio').value=ratio;input('seconds').value=seconds;dirty=true;estimate();};
    }
    for(const [id,[label]] of Object.entries(arcs))input('story').add(new Option(label,id));
    for(const c of categories)input('category').add(new Option(c,c));
    fill(defaults);
    f.oninput=e=>{
      dirty=true;
      if(e.target===input('ratio')&&e.target.value!=='16:9'&&+input('seconds').value>59)input('seconds').value=55;
      estimate();
    };
    f.onsubmit=e=>{e.preventDefault();guard(()=>create(false));};
    $('#filmReset').onclick=()=>fill(defaults);
    $('#filmSave').onclick=()=>guard(async()=>{
      if(!f.reportValidity())return;
      await connect();
      if(await send([{...store.rows.get('preferences'),id:'preferences',settings:settings()}]))msg('Shaxsiy sozlamalar saqlandi.');
    });
  }
  if(rows.length){
    const show=gallery(rows,guest,load,(key,mix)=>{
      if(dialog.open)selectMethod(key,mix);
      else open(false,[key,mix]);
    },async src=>{
      if(dialog.open)dialog.close();
      await refresh();location.hash=encodeURIComponent(src);window.onhashchange();
    });
    for(const b of document.querySelectorAll('.methodsOpen,#seeMethods')){
      b.hidden=false;
      b.onclick=()=>{ $('#lookDemo')?.pause();show(); };
    }
  }
  $('#filmClose').onclick=()=>dialog.close();
  dialog.onclose=()=>{$('#lookDemo')?.pause();editId=null;};
  $('#filmRefresh').onclick=()=>guard(()=>update(true));
  for(const b of document.querySelectorAll('.filmOpen')){
    if(guest)b.textContent='▷ Video navbati';
    b.onclick=()=>open(false);
    b.parentElement.hidden=false;
  }
  if(!guest)for(const b of document.querySelectorAll('.filmTen')){
    b.hidden=false;b.onclick=()=>open(true);
  }
  if(!guest){
    const resume=()=>retryPending().catch(()=>msg('Navbatni tiklab bo‘lmadi. Yangilashni bosing.'));
    window.addEventListener('online',resume);
    document.addEventListener('visibilitychange',resume);
    setInterval(resume,20000);
    resume();
  }
  setInterval(()=>{
    if(dialog.open&&!document.hidden&&!editId)guard(async()=>{
      if(store){await store.refresh();delivery(!store.waiting());}
      await update(false);
    });
  },30000);
  async function fromRivals(batch){
    if(guest||locked||!batch.length||batch.length>10)throw Error('busy');
    await guard(async()=>{
      await connect();
      dialog.showModal();
      filter='all';
      editId=null;
      const group=uuid(),created=Date.now();
      await store.refresh();
      const used=new Set([...store.rows.values()].filter(r=>r.action!=='cancel').map(r=>r.ideaId));
      batch=batch.filter(v=>!used.has(v.id));
      if(!batch.length){draw();return msg('Bu g‘oyalar avval navbatga qo‘shilgan.');}
      const options={...pref(),review:true,publish:'library'};
      await send(batch.map((v,i)=>({id:uuid(),group,created,priority:created+i,action:'start',
        mode:'ideas',topic:v.title,script:v.hook,variation:'1/1',settings:options,category:'',ideaId:v.id})));
      showIdeas();
    });
  }
  async function scene(v,action,params){
    if(guest||locked)throw Error('locked');
    locked=true;
    try{
      await connect();
      await store.refresh();
      const previous=store.rows.get(v.id);
      if(previous&&previous.version!==v.orderVersion)throw Error('pending');
      return await store.save([{id:v.id,version:previous?.version,priority:previous?.priority??v.created,
        group:v.group,action,base:v.digest,...params}]);
    }finally{locked=false;}
  }
  async function videos(){
    const data=await load();
    return guest?data.rows:data.rows.map(v=>({...v,editor:data.jobs[v.id]?.editor,
        orderVersion:data.jobs[v.id]?.version}));
  }
  return {load,videos,fromRivals,scene};
}
