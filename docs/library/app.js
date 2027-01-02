'use strict';
const $ = id => document.getElementById(id);
const main = document.querySelector('main');
const mobile = matchMedia('(max-width:900px)');
const el = (type, text, className) => {
  const node = document.createElement(type);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
};
function icon(id) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('class','ico');
  svg.setAttribute('aria-hidden','true');
  const use = document.createElementNS(svg.namespaceURI,'use');
  use.setAttribute('href','icons.svg#'+id);
  svg.append(use);
  return svg;
}
for (const i of document.querySelectorAll('[data-icon]')) i.replaceWith(icon(i.dataset.icon));
const video = $('player');
const vault=window.studio;
const viewer=!!vault.reader;
const styleNames={blender:'Blender · 3D',cinema:'Blender · 3D Cinema',saturn:'Saturn · Blender 3D',orbit:'Blender · Gravity Lab',scale:'Kosmik masshtab',stick:'Qahramon',micro:'Mikroskop',blueprint:'Texnik chizma',wave:'To‘lqinlar',classic:'Quvonch Classic'};
for(const [key,title] of Object.entries(styleNames))document.getElementById('styleKind').add(new Option(title,key));
import('./methods.js?v=52').then(m=>m.methods).then(rows=>{
  for(const {id,uz,num} of [...rows,{id:'opMix',uz:'Aralash usullar'}]){
    styleNames[id]=uz;
    $('styleKind').add(new Option((num?'#'+num+' ':'')+uz,id));
  }
}).catch(()=>{});
const filmPanel=import('./production.js?v=29').then(m=>m.setup(vault,()=>catalog,()=>refresh(true)))
  .catch(()=>{document.querySelectorAll('.filmBar').forEach(b=>b.hidden=true);});
const prefix=viewer?'quvonch.viewer.':'quvonch.';
if(viewer){
  video.setAttribute('controlslist','nodownload');
  video.oncontextmenu=e=>e.preventDefault();
  document.querySelector('.download').replaceChildren(el('span','Mehmon rejimi · Faqat tomosha qilish'));
  $('done').disabled=true;
  $('done').parentNode.lastChild.textContent=' YouTube’ga yuklangan';
  $('deviceTitle').textContent='Mehmon hisobi';
  $('syncStatus').nextElementSibling.textContent='YouTube belgilarini faqat sayt egasi o‘zgartiradi. Saqlanganlar mehmon hisobiga tegishli.';
}
const thumbs=new Map();
let currentUrl, selectedFile;
const getThumb=name=>{
  if(!thumbs.has(name))thumbs.set(name,vault.read(name).then(data=>
    URL.createObjectURL(new Blob([data],{type:'image/jpeg'}))).catch(err=>{thumbs.delete(name);throw err;}));
  return thumbs.get(name);
};
const lazy=new IntersectionObserver(entries=>{
  for(const {target,isIntersecting} of entries)if(isIntersecting){
    lazy.unobserve(target);
    getThumb(target.dataset.file).then(url=>target.src=url).catch(()=>{});
  }
},{rootMargin:'200px'});
function preview(v){
  selectedFile=v.src;
  video.removeAttribute('poster');
  video.removeAttribute('src');
  video.load();
  if(currentUrl)URL.revokeObjectURL(currentUrl);
  currentUrl=null;
  getThumb(v.poster).then(url=>{if(selectedFile===v.src)video.poster=url;}).catch(()=>{});
  $('start').disabled=true;
  vault.read(v.src).then(data=>{
    if(selectedFile!==v.src)return;
    currentUrl=URL.createObjectURL(new Blob([data],{type:'video/mp4'}));
    video.src=currentUrl;
    $('start').disabled=false;
  }).catch(()=>{if(selectedFile===v.src)toast('Video ochilmadi. Internetni tekshiring.');});
}
function download(button,name,type){
  button.href='#';
  button.onclick=async e=>{
    e.preventDefault();
    if(button.dataset.busy)return;
    const launcher=name==='films/Saturn-Control.exe';
    const original=button.textContent;
    if(launcher)button.textContent='Saturn-Control.exe yuklanmoqda…';
    button.dataset.busy='1';
    try{
      const reuse=name===selectedFile&&currentUrl;
      if(!reuse)toast('Fayl tayyorlanmoqda…');
      const url=reuse||URL.createObjectURL(new Blob([await vault.read(name)],{type}));
      const link=el('a');
      link.href=url;
      link.download=name.split('/').pop();
      link.click();
      if(launcher)toast('Saturn-Control.exe faylini oching. Render D diskda boshlanadi.');
      if(!reuse)setTimeout(()=>URL.revokeObjectURL(url),60000);
    }catch{toast('Faylni yuklab bo‘lmadi.');}
    finally{delete button.dataset.busy;if(launcher)button.textContent=original;}
  };
}
function saturnLink(){
  const a=el('a','Saturn 3D · Balanced / Ultra RTX ↓','detailTopic saturnLauncher');
  a.title='Saturn-Control.exe faylini oching. 1 — Balanced, 2 — Ultra RTX. 10 soniyadan keyin Balanced avtomatik boshlanadi.';
  download(a,'films/Saturn-Control.exe','application/octet-stream');
  return a;
}
const pad = n => String(n).padStart(2,'0');
const packName = v => v.pack ? pad(v.pack)+'-to‘plam' : v.language==='uz'?'O‘zbekcha':'Yangi videolar';
const time = sec => Math.floor(sec/60)+':'+pad(sec%60);
const norm = s => s.toLowerCase().normalize('NFKD').replace(/['’‘ʻʼ`\-]/g,'');
const key=prefix+'saved.v1';
let marks=new Set(), catalog=[], visible=[], active, section='home', timer, busy=false;
try {marks=new Set(JSON.parse(localStorage.getItem(key)||'[]'));} catch {}
const uploadKey=prefix+'uploaded.v1';
let uploaded=new Set();
try{uploaded=new Set(JSON.parse(localStorage.getItem(uploadKey)||'[]'));}catch{}
function setUploaded(v,checked){
  if(viewer)return;
  const next=new Set(uploaded);
  if(checked)next.add(v.src);else next.delete(v.src);
  try{localStorage.setItem(uploadKey,JSON.stringify([...next]));}
  catch{
    list();
    toast('Belgi saqlanmadi. Brauzer xotirasini tekshiring.');
    return;
  }
  uploaded=next;
  syncChange('u',v.src,checked);
  const i=visible.indexOf(v);
  const neighbor=visible[i+1]||visible[i-1];
  list(active===v && section!=='saved'?neighbor?.src:active?.src,active===v);
  toast(checked?'YouTube’ga yuklanganlarga qo‘shildi':'Videolarga qaytarildi');
}
$('done').onchange=e=>setUploaded(active,e.target.checked);
window.addEventListener('storage',e=>{
  if(e.key===key || e.key===null)marks=new Set(JSON.parse(localStorage.getItem(key)||'[]'));
  else if(e.key!==uploadKey)return;
  uploaded=new Set(JSON.parse(localStorage.getItem(uploadKey)||'[]'));
  list();
});
function toast(s){
  $('toast').textContent=s;
  clearTimeout(timer);
  timer=setTimeout(()=>$('toast').textContent='',2300);
}
async function copy(text,notice='Nusxalandi'){
  try{await navigator.clipboard.writeText(text);toast(notice);}
  catch{
    const dialog=$('manual'), area=dialog.querySelector('textarea');
    area.value=text;
    dialog.showModal();
    area.select();
  }
}
$('manual').querySelector('button').onclick=()=>$('manual').close();
function fields(v){
  return [['Video nomi',v.title],['O‘zbekcha nomi',v.uz],['Tavsif',v.description],['Teglar',v.tags],['Ssenariy',v.script],
    ['Yaratilgan vaqt',v.created&&new Date(v.created).toLocaleString('uz-UZ',{timeZone:'Asia/Tashkent'})],
    ['Bella',!viewer&&v.cost!=null?v.cost+' kredit':'']].filter(([,text])=>text);
}
function full(v){
  return fields(v).map(([label,text])=>label+'\n'+text).join('\n\n');
}
function wordPanel(v){
  const {frames,fps,focus,source,matched,maxMs}=v.wordSync;
  const words=v.script.trim().split(/\s+/);
  if(!fps||frames.length!==words.length)return;
  const panel=el('details',undefined,'speechPanel');
  panel.append(el('summary','So‘z va kadr · '+words.length+' so‘z'),
    el('p',source==='speech'?matched+' ta so‘z ovozga moslandi. '+(words.length-matched)+' tasi taxminiy.':'So‘z vaqtlari taxminiy.'),
    el('p','So‘zni bosing va shu joydan eshiting. Binafsha rang tayanch so‘zlarni bildiradi.'));
  const list=el('div'),status=el('output','Kadrga yaxlitlash · ≤ '+maxMs+' ms');
  const buttons=words.map((word,i)=>{
    const b=el('button',word,focus.includes(i)?'anchorWord':'');
    b.type='button';
    const time=frames[i]/fps;
    b.title=time.toFixed(2)+' s · '+frames[i]+'-kadr';
    b.onclick=()=>{
      if(!video.readyState)return toast('Video yuklanmoqda. Biroz kuting.');
      video.currentTime=time;
      video.play().catch(()=>toast('Ijro tugmasini bosing.'));
    };
    list.append(b);
    return b;
  });
  let last=-1;
  function follow(){
    const i=frames.findLastIndex(f=>f<=video.currentTime*fps+.001);
    if(i===last)return;
    buttons[last]?.removeAttribute('aria-current');
    last=i;
    if(i<0){status.textContent='Ovoz boshlanishi kutilmoqda';return;}
    const b=buttons[i];
    b.setAttribute('aria-current','true');
    status.textContent=b.title+' · '+words[i];
    if(b.offsetTop<list.scrollTop||b.offsetTop+b.offsetHeight>list.scrollTop+list.clientHeight)
      list.scrollTop=b.offsetTop-list.clientHeight/3;
  }
  panel.append(list,status);
  const {groups,captionStyle}=v.wordSync;
  if(groups?.length){
    panel.append(el('p',(captionStyle==='mint'?'Yalpiz':'Oltin')+' · '+groups.length+' ta ibora'));
    if(!viewer){
      const save=el('button','Subtitrni yuklash · SRT');
      save.type='button';
      save.onclick=()=>{
        const time=f=>new Date(Math.round(f*1000/fps)).toISOString().slice(11,23).replace('.',',');
        const srt=groups.map(([a,b,end],i)=>
          [i+1,time(frames[a])+' --> '+time(end),words.slice(a,b).join(' ')].join('\r\n')).join('\r\n\r\n');
        const link=el('a');
        link.download=v.src.split('/').pop().replace(/\.mp4$/,'.srt');
        link.href=URL.createObjectURL(new Blob([srt+'\r\n'],{type:'application/x-subrip;charset=utf-8'}));
        link.click();
        setTimeout(()=>URL.revokeObjectURL(link.href),30000);
      };
      panel.append(save);
    }
  }
  let raf=0;
  function refreshWord(){
    if(!panel.open||!panel.isConnected||active!==v)return;
    follow();
    if(!video.paused)raf=requestAnimationFrame(refreshWord);
  }
  function resumeWords(){
    cancelAnimationFrame(raf);
    refreshWord();
  }
  panel.ontoggle=()=>{
    if(panel.open&&active===v){
      video.ontimeupdate=resumeWords;
      resumeWords();
    }else if(video.ontimeupdate===resumeWords)video.ontimeupdate=null;
  };
  $('metadata').append(panel);
  const {sound}=v.wordSync;
  if(sound?.events?.length){
    const names={wind:'Shamol',leaf:'Barglar shitiri',rain:'Yomg‘ir',thunder:'Momaqaldiroq',river:'Daryo',wave:'Dengiz to‘lqini',drop:'Tomchi',bird:'Qush sayrashi',foot:'Qadamlar',paper:'Qog‘oz',tick:'Soat',pulse:'Yurak urishi',impact:'Zarba',air:'Havo oqimi',rise:'Ko‘tarilish',quiet:'Sukunat'};
    const track=el('details',undefined,'speechPanel lensPanel');
    const count=sound.events.filter(x=>x.kind!=='quiet').length;
    track.append(el('summary','Ovoz effektlari · '+count+' ta'),
      el('p','Effektni eshitish uchun vaqtni bosing. Ijro yarim soniya oldin boshlanadi.'));
    for(const event of sound.events){
      const row=el('button'),at=event.frame/fps;
      row.type='button';
      row.append(el('time',Math.floor(at/60)+':'+String(Math.floor(at%60)).padStart(2,'0')),
        el('span',names[event.kind]),el('b',words[event.word]||''));
      row.title=at.toFixed(2)+' s';
      row.onclick=()=>{
        if(!video.readyState)return toast('Video yuklanmoqda. Biroz kuting.');
        video.currentTime=Math.max(0,at-.5);
        video.play().catch(()=>toast('Ijro tugmasini bosing.'));
      };
      track.append(row);
    }
    if(Number.isFinite(sound.lufs)&&Number.isFinite(sound.truePeak))
      track.append(el('output','Stereo · '+sound.lufs+' LUFS · '+sound.truePeak+' dBTP'));
    $('metadata').append(track);
  }
  const {acting}=v.wordSync;
  if(acting?.some(Boolean)){
    const emotions={curious:'Qiziqish',surprised:'Hayrat',afraid:'Qo‘rquv',sad:'G‘amginlik',determined:'Qat’iyat',happy:'Quvonch',relieved:'Yengillik',calm:'Xotirjamlik'};
    const cast=el('details',undefined,'speechPanel lensPanel');
    cast.append(el('summary','Hissiyotlar · '+acting.filter(Boolean).length+' sahna'),
      el('p','Tayanch so‘z oldidan tomosha qilish uchun sahnani bosing.'));
    acting.forEach((part,i)=>{
      if(!part)return;
      const row=el('button');
      row.type='button';
      row.append(el('time','#'+(i+1)),el('span',emotions[part.emotion]),el('b',words[frames.indexOf(part.cue)]||''));
      row.onclick=()=>{
        if(!video.readyState)return toast('Video yuklanmoqda. Biroz kuting.');
        video.currentTime=Math.max(0,part.cue/fps-.65);
        video.play().catch(()=>toast('Ijro tugmasini bosing.'));
      };
      cast.append(row);
    });
    $('metadata').append(cast);
  }
  const {camera,cameraMode}=v.wordSync;
  if(camera?.length){
    const modes={auto:'Avtomatik',cinema:'Kinematik',gentle:'Sokin'};
    const moves={push:'Yaqinlashish',pull:'Uzoqlashish',pan:'Panorama',track:'Kuzatish',tilt:'Vertikal siljish',steady:'Barqaror'};
    const guide=el('details',undefined,'speechPanel lensPanel');
    guide.append(el('summary','Kamera · '+modes[cameraMode]+' · '+camera.length+' sahna'),
      el('p','Sahnani ochish uchun qatorni bosing. Ajratilgan so‘z kamera harakatiga yo‘nalish beradi.'));
    const time=f=>Math.floor(f/fps/60)+':'+String(Math.floor(f/fps)%60).padStart(2,'0');
    for(const shot of camera){
      const row=el('button');
      row.type='button';
      row.append(el('time',time(shot.start)),el('span',moves[shot.move]),el('b',words[frames.indexOf(shot.cue)]||''));
      row.title='Tayanch so‘z · '+(shot.cue/fps).toFixed(2)+' s';
      row.onclick=()=>{
        if(!video.readyState)return toast('Video yuklanmoqda. Biroz kuting.');
        video.currentTime=shot.start/fps;
        video.play().catch(()=>toast('Ijro tugmasini bosing.'));
      };
      guide.append(row);
    }
    $('metadata').append(guide);
  }
}
function qualityPanel(v){
  const q=v.quality;
  if(!q?.shots?.length)return;
  const box=el('details',undefined,'frameQC');
  box.dataset.state=q.held?'hold':q.total?'warn':'pass';
  const summary=el('summary','Kadr nazorati');
  summary.append(el('strong',q.held?'Tekshirish kerak':q.total?q.total+' ta ogohlantirish':'Muammo topilmadi'));
  box.append(summary,el('p',q.frames+' kadr · '+q.fps+' fps · '+q.shots.length+' sahna'));
  const labels={flash:'Keskin chaqnash',black:'Qora kadr',white:'Oq kadr',flat:'Bir xil rang',
    caption:'Subtitr rangi topilmadi',freeze:'Harakat juda kam',timing:'Kadr vaqti siljigan'};
  const position=el('output'),slider=el('input'),strip=el('div',undefined,'qcShots');
  Object.assign(slider,{type:'range',min:0,max:q.frames-1,step:1,value:0});
  slider.setAttribute('aria-label','Kadrni tanlash');
  const stamp=n=>(n/q.fps).toFixed(2)+' s';
  const show=n=>{
    slider.value=n;
    position.textContent=(n+1)+' / '+q.frames+' · '+stamp(n);
    const idx=q.shots.findIndex(s=>s.start<=n&&n<s.end);
    for(const [i,button] of [...strip.children].entries())button.setAttribute('aria-current',String(i===idx));
  };
  const seek=n=>{
    if(!video.readyState)return toast('Video ochilishini kuting.');
    const frame=Math.min(q.frames-1,Math.max(0,n));
    video.pause();
    $('start').hidden=true;
    video.currentTime=(frame+.25)/q.fps;
    show(frame);
  };
  const button=(label,fn)=>{
    const b=el('button',label);b.type='button';b.onclick=fn;return b;
  };
  q.shots.forEach((shot,i)=>{
    const b=button(String(i+1),()=>seek(shot.start));
    b.title=(i+1)+'-sahna · '+stamp(shot.start)+' · '+shot.alerts+' ta ogohlantirish';
    b.setAttribute('aria-label',b.title);
    if(shot.alerts)b.className='qcAlert';
    strip.append(b);
  });
  const controls=el('div',undefined,'qcSteps');
  controls.append(button('−1',()=>seek(+slider.value-1)),position,button('+1',()=>seek(+slider.value+1)));
  slider.oninput=()=>seek(+slider.value);
  box.append(strip,slider,controls);
  if(viewer)box.append(el('small','Mehmon nusxasida kadr vaqti taxminiy. Hisobot asl videoga tegishli.'));
  for(const issue of q.issues){
    const b=button((issue.hold?'⚠ ':'')+labels[issue.kind]+' · '+stamp(issue.start)+' · '+(issue.start+1)+'–'+issue.end,()=>seek(issue.start));
    b.className='qcIssue';
    box.append(b);
  }
  if(q.total>q.issues.length)box.append(el('small',q.total+' holatdan '+q.issues.length+' tasi ko‘rsatildi.'));
  box.append(el('small','Kadr vaqtining eng katta og‘ishi '+q.timingMs+' ms.'+
    (q.captionFrames?' Subtitr rangi '+q.colored+' / '+q.captionFrames+' kadrda aniqlandi.':'')));
  const follow=()=>show(Math.min(q.frames-1,Math.max(0,Math.floor(video.currentTime*q.fps+.001))));
  box.ontoggle=()=>{
    if(box.open&&box.isConnected){
      follow();
      video.addEventListener('timeupdate',follow);
    }else video.removeEventListener('timeupdate',follow);
  };
  box.cleanup=()=>video.removeEventListener('timeupdate',follow);
  $('metadata').append(box);
}
function showDetails(v){
  $('metadata').querySelector('.frameQC')?.cleanup();
  video.ontimeupdate=null;
  $('metadata').replaceChildren();
  if(v.group&&v.wordSync?.groups){
    const batch=catalog.filter(item=>item.group===v.group);
    if(batch.length>1){
      const next=batch[(batch.indexOf(v)+1)%batch.length];
      const jump=el('button','Shu to‘plamdagi keyingi video →','batchJump');
      jump.title=next.title;
      jump.onclick=()=>{location.hash=encodeURIComponent(next.src);};
      $('metadata').append(jump);
    }
  }
  for(const [label,text] of fields(v)){
    const field=el('div',undefined,'field');
    const header=el('div',undefined,'line');
    const tags=label==='Teglar'?text.split(',').map(t=>t.trim()).filter(Boolean):null;
    const btn=el('button');
    btn.append(icon('copy'),'Nusxalash');
    btn.setAttribute('aria-label',label+' · nusxalash');
    btn.onclick=()=>copy(text,label+' nusxalandi');
    header.append(el('b',label+(tags?' ('+tags.length+')':'')),btn);
    const value=el('p');
    value.lang=label==='O‘zbekcha nomi'?'uz':v.language;
    if(tags){
      value.className='tags';
      value.append(...tags.map(t=>el('span',t)));
    }else{
      for(const part of text.split(/(#[\p{L}\d_]+)/gu))
        value.append(part.startsWith('#')?el('span',part,'hash'):part);
    }
    field.append(header,value);
    $('metadata').append(field);
    if(label==='Video nomi'){
      if(v.style!=='orbit'&&v.src.startsWith('films/')&&v.quality?.shots?.length&&v.wordSync?.boundaries){
        const open=el('button',v.editor?.candidate?'Sahnalarni taqqoslash · Yangi variant':'Sahna muharriri · '+v.quality.shots.length,'batchJump');
        open.onclick=async()=>{
          if(!video.readyState)return toast('Video ochilishini kuting.');
          video.pause();
          try{
            const module=await import('./scenes.js?v=1');
            module.show(v,video.src,vault,await filmPanel,viewer,refresh);
          }catch{toast('Muharrir ochilmadi. Sahifani yangilang.');}
        };
        $('metadata').append(open);
      }
      qualityPanel(v);
    }
    if(label==='Video nomi'&&v.wordSync&&v.script)wordPanel(v);
  }
  if(!v.description || !v.tags) $('metadata').append(el('p','YouTube matnlari hali to‘liq emas.'));
  $('watch').classList.toggle('wideFilm',v.ratio==='16:9');
  $('info').replaceChildren(...[packName(v),v.language==='uz'?'O‘zbekcha':v.language==='ru'?'Ruscha':'Inglizcha',time(Math.round(v.seconds)),(v.bytes/1000000).toFixed(1)+' MB'].map(s=>el('span',s)));
  if(v.style)$('info').append(el('span',styleNames[v.style]||v.style),el('span',v.ratio));
  const topic=el('button',v.category.name,'detailTopic');
  topic.prepend(topicIcon(v.category));
  topic.onclick=()=>choose(v.category.name);
  $('info').append(topic);
  if(!viewer){
    if(v.id==='c82c3c6c-a4a1-4490-b7bc-7b69a985323b'){
      $('info').append(saturnLink());
    }
    download($('mp4'),v.src,'video/mp4');
    $('mp4').download=v.src.split('/').pop();
    $('zip').hidden=!v.archive;
    if(v.archive){
      download($('zip'),v.archive,'application/zip');
      $('zip').title=packName(v)+'ni yuklab olish';
    }
  }
  document.querySelector('.fields').scrollTop=0;
}
function markState(){
  const marked=marks.has(active?.src);
  $('save').setAttribute('aria-pressed',marked);
  $('save').title=marked?'Saqlanganlardan olib tashlash':'Saqlash';
  $('save').setAttribute('aria-label',$('save').title);
  $('stars').textContent=marks.size||'';
}
function select(v,scroll=true){
  $('done').checked=uploaded.has(v?.src);
  const pos=visible.indexOf(v);
  $('watch').hidden=!v;
  $('empty').hidden=!!v;
  if(!v){
    video.pause();
    if(mobile.matches)main.classList.add('browse');
    $('empty').querySelector('p').textContent=section==='saved'&&!marks.size?'Xatcho‘p tugmasi bilan videolarni saqlang.':'Qidiruv yoki filtrni o‘zgartiring.';
    if(section==='uploaded'&&!uploaded.size)$('empty').querySelector('p').textContent=viewer?'Yuklangan deb belgilangan video yo‘q.':'YouTube’ga yuklagan videolaringizni belgilang.';
    history.replaceState(null,'',location.pathname+location.search);
    active=null;
    markState();
    return;
  }
  if(active!==v){
    if(active?.src!==v.src || active?.bytes!==v.bytes || active?.media!==v.media){
      video.pause();
      preview(v);
      $('start').hidden=false;
    }
    active=v;
    showDetails(v);
    history.replaceState(null,'',location.pathname+'#'+encodeURIComponent(v.src));
  }
  $('place').textContent=(pos+1)+' / '+visible.length;
  $('prev').disabled=pos===0;
  $('next').disabled=pos===visible.length-1;
  const rows=$('list').querySelectorAll('.row');
  for(let i=0;i<rows.length;i++){
    rows[i].classList.toggle('active',i===pos);
    rows[i].setAttribute('aria-current',i===pos?'true':'false');
  }
  if(scroll && pos===0)$('list').scrollTop=0;
  else if(scroll)rows[pos]?.scrollIntoView({block:'nearest'});
  markState();
}
function enter(v){
  main.classList.remove('browse');
  main.scrollTop=0;
  select(v);
}
const otherTopic={name:'Boshqa mavzular',icon:'layout-grid',color:'#6743da'};
const allTopics={name:'Barcha kategoriyalar',icon:'layout-grid',color:'#6743da'};
const sections={home:'Videolar',saved:'Saqlanganlar',uploaded:'YouTube’ga yuklanganlar'};
let chosen='', groups=new Map();

function topicIcon(topic){
  const tile=el('span',undefined,'topicIcon');
  tile.style.setProperty('--tone',topic.color);
  const svg=icon(topic.icon);
  svg.querySelector('use').setAttribute('href','topics.svg#'+topic.icon);
  tile.append(svg);
  return tile;
}
function choose(name){
  chosen=name;
  $('topics').close();
  if(mobile.matches){
    video.pause();
    main.classList.add('browse');
  }
  list(null,false);
  $('list').scrollTop=0;
}
function topicMenu(rows){
  groups=new Map();
  for(const v of rows){
    const name=v.category.name;
    if(!groups.has(name))groups.set(name,[]);
    groups.get(name).push(v);
  }
  const selected=groups.get(chosen)?.[0]?.category;
  if(!selected)chosen='';
  for(const id of ['chooseTopic','mobileTopic']){
    const button=$(id);
    const text=selected?.name || (id==='mobileTopic'?'Kategoriyalar':allTopics.name);
    button.replaceChildren(topicIcon(selected||allTopics),el('span',text,'topicTitle'),icon('chevron-down'));
    button.title='Kategoriyalar · '+text;
  }
  $('scope').textContent=sections[section]+' · '+groups.size+' ta kategoriya · '+rows.length+' ta video';
  const grid=$('topicGrid');
  grid.replaceChildren();
  function option(topic,n,selected){
    const button=el('button',undefined,'topicOption');
    button.setAttribute('aria-pressed',selected);
    button.append(topicIcon(topic),el('span',topic.name),el('small',n));
    button.onclick=()=>choose(topic===allTopics?'':topic.name);
    grid.append(button);
  }
  option(allTopics,rows.length,!chosen);
  const topics=[...groups.values()].sort((a,b)=>a[0].category.name.localeCompare(b[0].category.name,'uz'));
  for(const items of topics)option(items[0].category,items.length,items[0].category.name===chosen);
  if(!rows.length)grid.append(el('p','Bu bo‘limda mos video yo‘q. Filtrlarni tekshiring.'));
}
function openTopics(){
  $('topics').showModal();
  $('topicGrid').querySelector('[aria-pressed=true]')?.focus();
}
$('chooseTopic').onclick=$('mobileTopic').onclick=openTopics;
$('topics').onclick=e=>{
  if(e.target!==$('topics'))return;
  const b=e.target.getBoundingClientRect();
  if(e.clientX<b.left || e.clientX>b.right || e.clientY<b.top || e.clientY>b.bottom)$('topics').close();
};

const shelfOf=v=>Number(v?.seconds)>120?'long':'short';
let shelf='short';
function followShelf(src){
  const item=catalog.find(v=>v.src===src);
  if(item)shelf=shelfOf(item);
}
for(const id of ['short','long']){
  $(id+'Shelf').onclick=()=>{
    if(shelf===id)return;
    shelf=id;
    clearFilters();
    list(null);
  };
}
function list(prefer=active?.src,scroll=true){
  for(const id of ['home','saved','uploaded']) $(id).setAttribute('aria-pressed',section===id);
  const doneCount=catalog.filter(v=>uploaded.has(v.src)).length;
  $('doneCount').textContent=doneCount;
  $('doneCount').title='Belgilangan videolar';
  const query=norm($('query').value).trim().split(/\s+/);
  const pack=$('pack').value, lang=$('lang').value;
  const inSection=v=>section==='saved'?marks.has(v.src):uploaded.has(v.src)===(section==='uploaded');
  const available=catalog.filter(inSection);
  for(const id of ['short','long']){
    const tab=$(id+'Shelf');
    tab.setAttribute('aria-pressed',id===shelf);
    tab.querySelector('small').textContent=available.filter(v=>shelfOf(v)===id).length;
    tab.title=id==='short'?'2:00 gacha':'2:00 dan uzun';
  }
  const style=$('styleKind').value;
  const order=$('order').value;
  visible=available.filter(v=>shelfOf(v)===shelf&&(!lang||v.language===lang)&&
    (!style||(v.style||'classic')===style||v.methods?.includes(style))&&
    (!pack||String(v.pack)===pack)&&query.every(word=>v.search.includes(word)));
  topicMenu(visible);
  if(chosen)visible=[...groups.get(chosen)];
  else if(order==='group')visible=[...groups.values()].flat();
  if(order==='old') visible.reverse();
  if(order==='az') visible.sort((a,b)=>a.title.localeCompare(b.title));
  if(order==='length') visible.sort((a,b)=>b.seconds-a.seconds);
  $('filter').classList.toggle('on',!!(pack||lang||style));
  $('count').textContent=catalog.length;
  $('count').title='Jami videolar';
  $('matches').textContent=visible.length+' ta video';
  lazy.disconnect();
  const fragment=document.createDocumentFragment();
  let previousTopic='';
  for(const v of visible){
    if(!chosen && order==='group' && previousTopic!==v.category.name){
      previousTopic=v.category.name;
      const heading=el('button',undefined,'groupTitle');
      heading.append(topicIcon(v.category),el('span',previousTopic),el('small',groups.get(previousTopic).length),icon('chevron-right'));
      heading.onclick=()=>choose(v.category.name);
      fragment.append(heading);
    }
    const row=el('div',undefined,'row');
    const open=el('button',undefined,'open');
    const label=el('label',undefined,'check');
    const check=el('input');
    check.type='checkbox';
    check.checked=uploaded.has(v.src);
    check.disabled=viewer;
    label.title=viewer?(check.checked?'YouTube’ga yuklangan':'Hali yuklanmagan'):check.checked?'Videolarga qaytarish':'YouTube’ga yukladim';
    check.setAttribute('aria-label',label.title+' · '+v.title);
    check.onchange=()=>setUploaded(v,check.checked);
    label.append(check);
    const thumb=el('span',undefined,'thumb');
    const image=el('img');
    image.loading='lazy';
    image.dataset.file=v.poster;
    lazy.observe(image);
    image.alt='';
    thumb.append(image,el('time',time(Math.round(v.seconds))));
    const caption=el('span');
    const subtitle=el('span',packName(v)+'  ·  '+v.language.toUpperCase(),'sub');
    if(marks.has(v.src)) subtitle.append(icon('bookmark'));
    caption.append(el('span',v.title,'name'),subtitle);
    if(order!=='group'&&!chosen)caption.append(el('span',v.category.name,'rowTopic'));
    open.append(thumb,caption);
    row.append(open,label);
    open.title=v.title;
    open.onclick=()=>enter(v);
    fragment.append(row);
  }
  if(!visible.length) fragment.append(el('p',section==='saved'&&!marks.size?'Saqlangan video yo‘q.':'Hech narsa topilmadi.'));
  $('list').replaceChildren(fragment);
  select(visible.find(v=>v.src===prefer)||visible[0],scroll);
}
function clearFilters(){
  $('styleKind').value=$('pack').value=$('lang').value=$('query').value='';
  chosen='';
  $('order').value='group';
}
function browse(id){
  section=id;
  clearFilters();
  if(mobile.matches){main.classList.add('browse');video.pause();}
  list();
}
$('home').onclick=()=>browse('home');
$('saved').onclick=()=>browse('saved');
$('uploaded').onclick=()=>browse('uploaded');
$('empty').querySelector('button').onclick=()=>browse('home');
$('reset').onclick=()=>{clearFilters();list(null);};
$('filter').onclick=()=>{
  $('filters').hidden=!$('filters').hidden;
  $('filter').setAttribute('aria-expanded',!$('filters').hidden);
};
$('query').oninput=()=>list(null);
for(const key of ['order','pack','lang','styleKind']) $(key).onchange=()=>list(null);
$('next').onclick=()=>enter(visible[visible.indexOf(active)+1]);
$('prev').onclick=()=>enter(visible[visible.indexOf(active)-1]);
$('back').onclick=()=>{video.pause();main.classList.add('browse');select(active);};
$('save').onclick=()=>{
  const id=active.src;
  if(marks.has(id))marks.delete(id);else marks.add(id);
  try{localStorage.setItem(key,JSON.stringify([...marks]));syncChange('s',id,marks.has(id));toast(marks.has(id)?'Saqlandi':'Saqlanganlardan olib tashlandi');}
  catch{toast('Faqat shu sahifada saqlandi');}
  list();
};
$('link').onclick=()=>copy(location.href,'Havola nusxalandi');
$('all').onclick=()=>copy(full(active),'Barcha matnlar nusxalandi');
$('textfile').onclick=()=>{
  const a=el('a');
  a.href=URL.createObjectURL(new Blob([full(active)],{type:'text/plain;charset=utf-8'}));
  a.download=active.src.split('/').pop().replace(/\.mp4$/,'.txt');
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
$('start').onclick=()=>video.play().catch(()=>toast(viewer?'Video ochilmadi. Qayta urinib ko‘ring.':'Video ochilmadi. MP4 faylini yuklab ko‘ring.'));
video.onplay=()=>$('start').hidden=true;
video.onended=()=>$('start').hidden=false;
function deepLink(){
  try{return decodeURIComponent(location.hash.slice(1));}catch{return '';}
}
window.onhashchange=()=>{followShelf(deepLink());section=uploaded.has(deepLink())?'uploaded':'home';clearFilters();main.classList.remove('browse');list(deepLink());};
let previous='';
async function refresh(manual=false){
  if(busy)return;
  busy=true;
  try{
    const [base,extra]=await Promise.all([vault.catalog(),filmPanel.then(p=>p?.videos())]);
    const text=extra?.length?JSON.stringify([...extra,...JSON.parse(base)]):base;
    if(text===previous){if(manual)toast('Kutubxona yangilangan');return;}
    const records=JSON.parse(text);
    const first=!previous;
    const added=records.filter(v=>!catalog.some(item=>item.src===v.src)).length;
    for(const v of records)if(v.media!==catalog.find(old=>old.src===v.src)?.media)thumbs.delete(v.poster);
    catalog=records.map(v=>{
      const category=v.category||otherTopic;
      const search=norm([v.title,v.uz,v.description,v.tags,v.src,category.name,packName(v)].join(' '));
      return {...v,category,search};
    });
    const pack=$('pack').value;
    $('pack').replaceChildren(new Option('Barchasi',''));
    for(const n of new Set(catalog.map(v=>v.pack))) $('pack').add(new Option(n?pad(n)+'-to‘plam':'Alohida',n));
    $('pack').value=pack;
    if(first){
      const requested=new URLSearchParams(location.search).get('pack');
      if(requested && catalog.some(v=>String(v.pack)===requested) && !deepLink()){
        $('pack').value=requested;
        if(!catalog.some(v=>String(v.pack)===requested && !uploaded.has(v.src)))section='uploaded';
      }
      if(uploaded.has(deepLink()))section='uploaded';
    }
    if(first&&!deepLink()){
      const topic=new URLSearchParams(location.search).get('category');
      chosen=catalog.find(v=>v.category.icon===topic)?.category.name||'';
    }
    if(first)followShelf(deepLink());
    list(first?deepLink():active?.src);
    previous=text;
    if(!first)toast(added?added+' ta yangi video qo‘shildi':'Kutubxona yangilandi');
  }catch{
    if(!catalog.length)$('list').textContent='Kutubxona ochilmadi. Yangilash tugmasini bosing.';
    toast('Kutubxonani yangilab bo‘lmadi');
  }finally{busy=false;}
}
$('refresh').onclick=()=>refresh(true);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh();});
setInterval(()=>{if(!document.hidden)refresh();},120000);
refresh();

// Only opt-in devices load the signing library or contact relays.
const pendingKey=prefix+'pending.v1';
let syncChange=(type,id,checked)=>{

  const pending=JSON.parse(localStorage.getItem(pendingKey)||'{}');
  pending[type+id]=[checked,Date.now()];
  localStorage.setItem(pendingKey,JSON.stringify(pending));
};
$('sync').onclick=()=>$('devices').showModal();
$('retry').onclick=()=>location.reload();
function connectDevices(code){

  $('sync').dataset.status='wait';
  $('syncStatus').textContent='Ulanmoqda…';
  import('./sync.js?v=2').then(async ({connect})=>{
    let bookmarksReady=false,uploadsReady=false;
    function showStatus(ok,text){
      $('syncStatus').textContent=text;
      $('sync').title=text;
      $('sync').dataset.status=ok?'ok':'wait';
    }
    function update(){
      const ok=bookmarksReady&&uploadsReady;
      showStatus(ok,ok?'Mehmon saqlagan videolar va YouTube belgilari sinxronlandi.':'Sinxronlash kutilmoqda…');
    }
    if(viewer)await connect(null,{
      reader:vault.reader,
      initial:{},
      apply(u){
        uploaded=u;
        localStorage.setItem(uploadKey,JSON.stringify([...u]));
        if(catalog.length)list(active?.src,false);
      },
      status(ok){uploadsReady=ok;update();}
    });
    return connect(code,{
      initial:viewer?{s:marks}:{u:uploaded,s:marks},
      onChange(fn){
        syncChange=fn;
        const pending=JSON.parse(localStorage.getItem(pendingKey)||'{}');
        for(const [field,args] of Object.entries(pending))fn(field[0],field.slice(1),...args);
        localStorage.removeItem(pendingKey);
      },
      apply(u,s){
        if(!viewer){
          uploaded=u;
          localStorage.setItem(uploadKey,JSON.stringify([...u]));
        }
        marks=s;
        localStorage.setItem(key,JSON.stringify([...s]));
        if(catalog.length)list(active?.src,false);
      },
      status(ok,text){
        if(!viewer)return showStatus(ok,text);
        bookmarksReady=ok;
        update();
      }
    });
  }).catch(()=>{$('syncStatus').textContent='Ulanib bo‘lmadi. Internet va brauzer xotirasini tekshiring.';});
}
connectDevices(vault.sync);

// Only the owner gets a controller. YouTube credentials never enter this page.
{
  const panel=$('automation'), toggle=$('autoSwitch');
  const form=$('autoSettings'), limit=$('dailyCount'), release=$('dailyTime'), save=$('saveSchedule');
  const feedback=$('scheduleNotice');
  if(viewer){
    form.remove();
    toggle.remove();
    panel.querySelector('.autoFoot a').remove();
    $('autoNote').textContent='Faqat ko‘rish · Jadvalni faqat sayt egasi boshqaradi.';
  }
  const noticeText=$('autoNote').textContent;
  const tz='Asia/Tashkent';
  const months='yanvar fevral mart aprel may iyun iyul avgust sentabr oktabr noyabr dekabr'.split(' ');
  const calendarParts=new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'numeric',timeZone:tz});
  function dayLabel(date){
    const parts=Object.fromEntries(calendarParts.formatToParts(date).map(p=>[p.type,p.value]));
    return Number(parts.day)+'-'+months[Number(parts.month)-1];
  }
  const clock=new Intl.DateTimeFormat('uz-UZ',{hour:'2-digit',minute:'2-digit',hourCycle:'h23',timeZone:tz});
  const statuses={scheduled:'Rejalashtirilgan',unknown:'Tekshiring',pending:'Yuklanmoqda',public:'Ommaviy',
    accessible:'Ochiq havola',blocked:'Tekshiring',manual_public:'Qo‘lda chiqarilgan'};
  let api,setting,data,selectedDay,changing=false,reading=false,editing=false;
  function updateFields(){
    if(viewer)return;
    const locked=changing||!setting?.confirmed;
    limit.disabled=release.disabled=locked;
    save.disabled=locked||!editing;
    toggle.disabled=locked||editing;
  }
  if(!viewer){
    form.hidden=false;
    form.oninput=()=>{
      editing=limit.valueAsNumber!==setting?.limit||release.value!==setting?.time;
      feedback.textContent=editing?'Kunlik son 1 dan 100 gacha. Amaldagi YouTube limiti pastroq bo‘lishi mumkin.':'';
      updateFields();
    };
    form.onsubmit=e=>{
      e.preventDefault();
      if(form.reportValidity()&&editing&&setting?.confirmed)change(setting.enabled,{limit:limit.valueAsNumber,time:release.value});
    };
    updateFields();
  }
  $('autoOpen').hidden=false;

  function displaySwitch(value){
    if(editing&&value&&setting&&value.id!==setting.id){
      editing=false;
      feedback.textContent='Boshqa qurilmada sozlama o‘zgardi. Yangi qiymatlarni tekshiring.';
    }
    setting=value;
    $('autoSummary').textContent=value?.confirmed?
      value.time+' · Toshkent · Kuniga '+value.limit+' tagacha':'Toshkent vaqti';
    if(!viewer&&value&&!editing){
      limit.value=value.limit;
      release.value=value.time;
    }
    updateFields();
    toggle.setAttribute('aria-checked',String(!!value?.enabled && value.confirmed));
    $('autoLabel').textContent=!value?'Ulanish tasdiqlanmadi':!value.confirmed?'Holat tasdiqlanmadi':
      value.enabled?'Avtomatik yuklash yoqilgan':'Avtomatik yuklash o‘chirilgan';
    $('autoNote').textContent=value?.confirmed?noticeText:
      'Tasdiq bo‘lmasa, yangi video yuborilmaydi. Yangilash tugmasini bosing.';
  }

  // Rebuild the preview immediately from the same randomized daily ordering as the worker.
  function calendarEntries(){
    if(!setting?.confirmed)return data.entries.filter(e=>e.status!=='forecast');
    if(!data.orders)return data.entries.filter(e=>e.status!=='forecast'||
      (setting.limit===(data.limit??10)&&setting.time===(data.time??'04:00')));
    const entries=data.entries.filter(e=>e.status!=='forecast');
    const taken=new Set([...uploaded,...entries.map(e=>e.src)]);
    const dateKey=stamp=>new Date(Date.parse(stamp)+5*3600000).toISOString().slice(0,10);
    let days=0;
    for(const [day,order] of Object.entries(data.orders).sort(([a],[b])=>a.localeCompare(b))){
      const when=Date.parse(day+'T'+setting.time+':00+05:00');
      if(when<Date.now()+600000||days>=4)continue;
      days++;
      let count=entries.filter(e=>dateKey(e.at)===day).length;
      for(const src of order){
        if(count>=setting.limit)break;
        if(taken.has(src))continue;
        taken.add(src);
        entries.push({src,at:new Date(when).toISOString().replace('.000Z','Z'),status:'forecast'});
        count++;
      }
    }
    return entries;
  }
  function renderDays(){
    if(!data)return;
    const grouped=new Map();
    for(const entry of calendarEntries()){
      if(!grouped.has(entry.at))grouped.set(entry.at,[]);
      grouped.get(entry.at).push(entry);
    }
    const days=[...grouped.keys()].sort();
    const next=days.find(d=>Date.parse(d)>Date.now())||days.at(-1);
    if(!grouped.has(selectedDay))selectedDay=next;
    $('autoDays').replaceChildren();
    for(const d of days){
      const date=new Date(d);
      const btn=el('button',dayLabel(date));
      const items=grouped.get(d);
      const confirmed=items.filter(e=>e.status!=='forecast').length;
      btn.append(el('span',clock.format(date)+' · '+(confirmed?confirmed+' ta':'Taxminiy')));
      btn.setAttribute('aria-pressed',d===selectedDay);
      btn.onclick=()=>{selectedDay=d; renderDays();$('autoBody').scrollTop=0;};
      $('autoDays').append(btn);
    }
    const activeDay=$('autoDays').querySelector('[aria-pressed=true]');
    if(activeDay)$('autoDays').scrollLeft=activeDay.offsetLeft-$('autoDays').offsetLeft-8;
    $('autoList').replaceChildren();
    const entries=grouped.get(selectedDay)||[];
    const scheduled=entries.filter(e=>e.status==='scheduled').length;
    const manual=entries.filter(e=>e.status==='manual_public').length;
    const forecast=entries.filter(e=>e.status==='forecast').length;
    const past=Date.parse(selectedDay)<=Date.now();
    const notes=[];
    if(scheduled)notes.push(past?'Chiqish vaqti o‘tdi. Ommaviy holati hali tekshirilmagan.':
      scheduled+' ta videoning chiqish vaqtini YouTube tasdiqladi.');
    if(manual)notes.push(manual+' ta video qo‘lda chiqarilgan.');
    if(forecast)notes.push(forecast+' ta taxminiy video. Tanlov yuklashgacha o‘zgarishi mumkin.');
    if(!entries.length)notes.push('Hozircha navbatda video yo‘q.');
    $('autoInfo').textContent=notes.join(' ');
    for(const entry of entries){
      const v=catalog.find(row=>row.src===entry.src);
      const line=el('div',undefined,'autoEntry');
      const image=el('img');
      image.alt='';
      if(v)getThumb(v.poster).then(url=>image.src=url).catch(()=>{});
      const open=el('button');
      const title=el('div',v?.title||'Video kutubxonada topilmadi');
      if(v)title.append(el('span',v.category.name+' · '+time(Math.round(v.seconds))));
      open.append(title);
      open.disabled=!v;
      open.onclick=()=>{
        panel.close();
        clearFilters();
        section=uploaded.has(v.src)?'uploaded':'home';
        followShelf(v.src);
        list(v.src);
        enter(v);
      };
      const label=entry.status==='forecast'?(uploaded.has(entry.src)?'Belgilangan':
        setting?.confirmed&&!setting.enabled?'Pauzada':'Taxminiy'):
        entry.status==='scheduled'&&past?'Tasdiq kutilmoqda':statuses[entry.status];
      const badge=el('small',label||'Tekshiring');
      badge.dataset.type=entry.status;
      line.append(image,open,badge);
      if(!viewer&&/^[\w-]{11}$/.test(entry.id||'')){
        const link=el('a');
        link.href='https://studio.youtube.com/video/'+entry.id+'/edit';
        link.target='_blank';
        link.rel='noopener noreferrer';
        link.title='YouTube Studio’da ochish';
        link.setAttribute('aria-label',link.title+' · '+v?.title);
        link.append(icon('arrow-up-right'));
        line.append(link);
      }
      $('autoList').append(line);
    }
    const stamp=new Date(data.updated);
    $('autoTime').textContent='Jadval yangilandi · '+dayLabel(stamp)+' '+clock.format(stamp);
  }

  async function calendar(decodePanel){
    const path='nizomovakmal2525-cpu/Quvonch_projects';
    const sources=['https://api.github.com/repos/'+path+'/contents/panel.bin?ref=youtube-state',
      'https://raw.githubusercontent.com/'+path+'/youtube-state/panel.bin'];
    for(const url of sources){
      try{
        const reply=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(9000)});
        if(!reply.ok)continue;
        const raw=url===sources[0]?Uint8Array.from(atob((await reply.json()).content),c=>c.charCodeAt(0)):
          new Uint8Array(await reply.arrayBuffer());
        data=await decodePanel(vault.sync,raw,vault.reader);
        renderDays();
        return;
      }catch{}
    }
    $('autoTime').textContent='Jadval yangilanmadi. Qayta urinib ko‘ring.';
    if(!data)$('autoInfo').textContent='Jadvalni olib bo‘lmadi.';
  }

  async function reloadPanel(){
    if(reading||changing)return;
    reading=true;
    $('autoRefresh').disabled=true;
    if(!data)$('autoInfo').textContent='Jadval yuklanmoqda…';
    try{
      const mod=await import('./automation.js?v=4');
      api??=await mod.controller(vault.sync,vault.reader);
      await Promise.all([calendar(mod.decodePanel),api.read().then(value=>{
        if(!changing){displaySwitch(value);renderDays();}
      }).catch(()=>{if(!changing)displaySwitch(null);})]);
    }catch{displaySwitch(null);$('autoInfo').textContent='Sahifani qayta oching.';}
    finally{reading=false;$('autoRefresh').disabled=false;}
  }
  if(!viewer)toggle.onclick=()=>change(!setting.enabled);
  async function change(enabled,options){
    if(viewer||changing||!setting?.confirmed)return;
    feedback.textContent='';
    changing=true;
    updateFields();
    $('autoLabel').textContent='Saqlanmoqda…';
    try{
      const result=await api.set(enabled,setting.id,options);
      editing=false;
      if(options){
        selectedDay=null;
        feedback.textContent='Saqlandi. Tizim yangi sozlamani keyingi tekshiruvda oladi.';
      }
      changing=false;
      displaySwitch(result);
      renderDays();
    }catch{
      editing=false;
      changing=false;
      displaySwitch(null);
      $('autoNote').textContent='O‘zgarish tasdiqlanmadi. Yangilash tugmasi bilan holatni tekshiring.';
    }
  };
  $('autoOpen').onclick=()=>{
    video.pause();
    selectedDay=null;
    if(!changing){
      editing=false;
      feedback.textContent='';
      displaySwitch(setting);
    }
    panel.showModal();
    $('autoBody').scrollTop=0;
    renderDays();
    reloadPanel();
  };
  $('autoRefresh').onclick=reloadPanel;
  setInterval(()=>{if(panel.open&&!document.hidden)reloadPanel();},60000);
  document.addEventListener('visibilitychange',()=>{if(panel.open&&!document.hidden)reloadPanel();});
}

if(!viewer){
  $('statsOpen').hidden=false;
  $('statsClose').onclick=()=>$('stats').close();
  $('statsOpen').onclick=()=>{
    video.pause();
    $('stats').showModal();
    $('statsRefresh').click();
  };
  const mobileStats=$('statsOpen').cloneNode(true);
  mobileStats.id='statsMobile';
  mobileStats.onclick=$('statsOpen').onclick;
  document.querySelector('.download').after(mobileStats);
  $('statsRefresh').onclick=async()=>{
    const content=$('statsContent');
    content.textContent='Hisobot olinmoqda…';
    $('statsRefresh').disabled=true;
    try{
      const {report}=await import('./analytics.js?v=2');
      await report(content,vault.sync,catalog);
    }catch{
      content.textContent='Hisobotni ochib bo‘lmadi. Internetni tekshirib, qayta urinib ko‘ring.';
    }finally{$('statsRefresh').disabled=false;}
  };
}

let ideasModule;
$('ideaClose').onclick=()=>$('ideas').close();
for(const button of document.querySelectorAll('.ideaOpen'))button.onclick=async()=>{
  video.pause();
  $('ideas').showModal();
  try{
    ideasModule??=import('./ideas.js?v=4').then(m=>m.setup(vault,()=>catalog));
    await (await ideasModule)();
  }catch{
    ideasModule=null;
    $('ideaState').textContent='G‘oyalarni ochib bo‘lmadi. Brauzerni yangilang.';
  }
};

let rivals;
for(const button of document.querySelectorAll('.rivalOpen'))button.onclick=async()=>{
  video.pause();
  try{
    rivals??=import('./rivals.js?v=1').then(async m=>m.setup(vault,()=>catalog,await filmPanel));
    await (await rivals)();
  }catch{
    rivals=null;toast('Raqobatchilar paneli ochilmadi. Sahifani yangilang.');
  }
};

let autopilot;
for(const button of document.querySelectorAll('.pilotOpen'))button.onclick=async()=>{
  video.pause();
  try{
    autopilot??=import('./autopilot.js?v=5').then(async m=>m.setup(vault,()=>catalog,()=>uploaded,await filmPanel));
    await (await autopilot)();
  }catch{
    autopilot=null;toast('Autopilot ochilmadi. Sahifani yangilang.');
  }
};

for(const bar of document.querySelectorAll('.filmBar')){
  const render=el('button','3D · Render Studio','renderOpen');
  render.setAttribute('aria-haspopup','dialog');
  render.onclick=async()=>{
    video.pause();
    try{(await import('./render-lab.js?v=10')).openLab(viewer,()=>catalog,refresh,saturnLink,selectedFile);}
    catch{toast('Render Studio ochilmadi');}
  };
  bar.append(render);
}

const testOpen=el('button','Test');
testOpen.id='testOpen';
testOpen.setAttribute('aria-haspopup','dialog');
testOpen.onclick=async()=>{
  testOpen.disabled=true;
  video.pause();
  try{(await import('./test-downloads.js?v=1')).openTests(vault,filmPanel);}
  catch{toast('Test bo‘limi ochilmadi. Sahifani yangilang.');}
  finally{testOpen.disabled=false;}
};
document.querySelector('header nav').append(testOpen);
if(new URLSearchParams(location.search).get('test')==='1')testOpen.click();
