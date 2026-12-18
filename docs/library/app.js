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
const source = name => '../'+name.split('/').map(encodeURIComponent).join('/');
const pad = n => String(n).padStart(2,'0');
const packName = v => v.pack ? pad(v.pack)+'-to‘plam' : v.language==='uz'?'O‘zbekcha':'Yangi videolar';
const time = sec => Math.floor(sec/60)+':'+pad(sec%60);
const norm = s => s.toLowerCase().normalize('NFKD').replace(/['’‘ʻʼ`\-]/g,'');
const key='quvonch.saved.v1';
let marks=new Set(), catalog=[], visible=[], active, section='home', timer, busy=false;
try {marks=new Set(JSON.parse(localStorage.getItem(key)||'[]'));} catch {}
const uploadKey='quvonch.uploaded.v1';
let uploaded=new Set();
try{uploaded=new Set(JSON.parse(localStorage.getItem(uploadKey)||'[]'));}catch{}
function setUploaded(v,checked){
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
  uploaded=new Set(JSON.parse(e.newValue||'[]'));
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
  return [['Video nomi',v.title],['O‘zbekcha nomi',v.uz],['Tavsif',v.description],['Teglar',v.tags]].filter(([,text])=>text);
}
function full(v){
  return fields(v).map(([label,text])=>label+'\n'+text).join('\n\n');
}
function showDetails(v){
  $('metadata').replaceChildren();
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
  }
  if(!v.description || !v.tags) $('metadata').append(el('p','YouTube matnlari hali to‘liq emas.'));
  $('info').replaceChildren(...[packName(v),v.language==='uz'?'O‘zbekcha':'Inglizcha',time(Math.round(v.seconds)),(v.bytes/1000000).toFixed(1)+' MB'].map(s=>el('span',s)));
  $('mp4').href=source(v.src);
  $('mp4').download=v.src.split('/').pop();
  $('zip').hidden=!v.archive;
  if(v.archive){
    $('zip').href=source(v.archive);
    $('zip').title=packName(v)+'ni yuklab olish';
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
    $('empty').querySelector('p').textContent=section==='saved'&&!marks.size?'Xatcho‘p tugmasi bilan videolarni saqlang.':'Qidiruv yoki filtrni o‘zgartiring.';
    if(section==='uploaded'&&!uploaded.size)$('empty').querySelector('p').textContent='YouTube’ga yuklagan videolaringizni belgilang.';
    history.replaceState(null,'',location.pathname+location.search);
    active=null;
    markState();
    return;
  }
  if(active!==v){
    if(active?.src!==v.src || active?.bytes!==v.bytes){
      video.pause();
      video.poster=source(v.poster);
      video.src=source(v.src);
      $('start').hidden=false;
    }
    active=v;
    showDetails(v);
    history.replaceState(null,'','#'+encodeURIComponent(v.src));
  }
  $('place').textContent=(pos+1)+' / '+visible.length;
  $('prev').disabled=pos===0;
  $('next').disabled=pos===visible.length-1;
  const rows=$('list').children;
  for(let i=0;i<rows.length;i++){
    rows[i].classList.toggle('active',i===pos);
    rows[i].setAttribute('aria-current',i===pos?'true':'false');
  }
  if(scroll) rows[pos]?.scrollIntoView({block:'nearest'});
  markState();
}
function enter(v){
  main.classList.remove('browse');
  main.scrollTop=0;
  select(v);
}
function list(prefer=active?.src,scroll=true){
  for(const id of ['home','saved','uploaded']) $(id).setAttribute('aria-pressed',section===id);
  const doneCount=catalog.filter(v=>uploaded.has(v.src)).length;
  $('doneCount').textContent=doneCount;
  $('doneCount').title='Belgilangan videolar';
  const query=norm($('query').value).trim().split(/\s+/);
  const pack=$('pack').value, lang=$('lang').value;
  const order=$('order').value;
  visible=catalog.filter(v=>(section==='saved'?marks.has(v.src):uploaded.has(v.src)===(section==='uploaded'))&&(!lang||v.language===lang)&&
    (!pack||String(v.pack)===pack)&&query.every(word=>v.search.includes(word)));
  if(order==='old') visible.reverse();
  if(order==='az') visible.sort((a,b)=>a.title.localeCompare(b.title));
  if(order==='length') visible.sort((a,b)=>b.seconds-a.seconds);
  $('filter').classList.toggle('on',!!(pack||lang));
  $('count').textContent=catalog.length;
  $('matches').textContent=visible.length+' ta video';
  const fragment=document.createDocumentFragment();
  for(const v of visible){
    const row=el('div',undefined,'row');
    const open=el('button',undefined,'open');
    const label=el('label',undefined,'check');
    const check=el('input');
    check.type='checkbox';
    check.checked=uploaded.has(v.src);
    label.title=check.checked?'Videolarga qaytarish':'YouTube’ga yukladim';
    check.setAttribute('aria-label',label.title+' · '+v.title);
    check.onchange=()=>setUploaded(v,check.checked);
    label.append(check);
    const thumb=el('span',undefined,'thumb');
    const image=el('img');
    image.loading='lazy';
    image.src=source(v.poster);
    image.alt='';
    thumb.append(image,el('time',time(Math.round(v.seconds))));
    const caption=el('span');
    const subtitle=el('span',packName(v)+'  ·  '+v.language.toUpperCase(),'sub');
    if(marks.has(v.src)) subtitle.append(icon('bookmark'));
    caption.append(el('span',v.title,'name'),subtitle);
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
  $('pack').value=$('lang').value=$('query').value='';
  $('order').value='recent';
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
for(const key of ['order','pack','lang']) $(key).onchange=()=>list(null);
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
$('start').onclick=()=>video.play().catch(()=>toast('Video ochilmadi. MP4 faylini yuklab ko‘ring.'));
video.onplay=()=>$('start').hidden=true;
video.onended=()=>$('start').hidden=false;
function deepLink(){
  try{return decodeURIComponent(location.hash.slice(1));}catch{return '';}
}
window.onhashchange=()=>{section=uploaded.has(deepLink())?'uploaded':'home';clearFilters();main.classList.remove('browse');list(deepLink());};
let previous='';
async function refresh(manual=false){
  if(busy)return;
  busy=true;
  try{
    const response=await fetch('catalog.json',{cache:'no-store'});
    if(!response.ok) throw Error();
    const text=await response.text();
    if(text===previous){if(manual)toast('Kutubxona yangilangan');return;}
    const records=JSON.parse(text);
    const first=!previous;
    const added=records.filter(v=>!catalog.some(item=>item.src===v.src)).length;
    catalog=records.map(v=>({...v,search:norm([v.title,v.uz,v.description,v.tags,v.src,packName(v)].join(' '))}));
    const pack=$('pack').value;
    $('pack').replaceChildren(new Option('Barchasi',''));
    for(const n of new Set(catalog.map(v=>v.pack))) $('pack').add(new Option(n?pad(n)+'-to‘plam':'Alohida',n));
    $('pack').value=pack;
    if(first && uploaded.has(deepLink()))section='uploaded';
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
const pendingKey='quvonch.pending.v1';
let syncChange=(type,id,checked)=>{
  if(!localStorage.getItem(syncKey))return;
  const pending=JSON.parse(localStorage.getItem(pendingKey)||'{}');
  pending[type+id]=[checked,Date.now()];
  localStorage.setItem(pendingKey,JSON.stringify(pending));
};
$('sync').onclick=()=>$('devices').showModal();
$('devices').onclose=()=>{
  $('secretCode').type='password';
  $('reveal').textContent='Ko‘rsatish';
  $('pairCode').value='';
};
$('reveal').onclick=()=>{
  const show=$('secretCode').type==='password';
  $('secretCode').type=show?'text':'password';
  $('reveal').textContent=show?'Yashirish':'Ko‘rsatish';
};
$('copyCode').onclick=async()=>{
  try{await navigator.clipboard.writeText($('secretCode').value);$('copyCode').textContent='Nusxalandi';}
  catch{$('secretCode').type='text';$('secretCode').select();}
};
const syncKey='quvonch.sync.v1';
function connectDevices(code){
  $('setup').hidden=true;
  $('connected').hidden=false;
  $('secretCode').value=code;
  $('sync').dataset.status='wait';
  $('syncStatus').textContent='Ulanmoqda…';
  import('./sync.js?v=1').then(({connect})=>connect(code,{
    initial:{u:uploaded,s:marks},
    onChange(fn){
      syncChange=fn;
      const pending=JSON.parse(localStorage.getItem(pendingKey)||'{}');
      for(const [field,args] of Object.entries(pending))fn(field[0],field.slice(1),...args);
      localStorage.removeItem(pendingKey);
    },
    apply(u,s){
      uploaded=u;
      marks=s;
      localStorage.setItem(uploadKey,JSON.stringify([...u]));
      localStorage.setItem(key,JSON.stringify([...s]));
      if(catalog.length)list(active?.src,false);
    },
    status(ok,text){
      $('syncStatus').textContent=text;
      $('sync').title=text;
      $('sync').dataset.status=ok?'ok':'wait';
    }
  })).catch(()=>{$('syncStatus').textContent='Ulanib bo‘lmadi. Internet va brauzer xotirasini tekshiring.';});
}
async function pair(create){
  try{
    const raw=create?Array.from(crypto.getRandomValues(new Uint8Array(16)),x=>x.toString(16).padStart(2,'0')).join(''):$('pairCode').value.toLowerCase().replace(/[\s-]/g,'');
    const seed=raw.slice(0,32);
    const sum=new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(seed)));
    const checked=seed+[...sum.slice(0,2)].map(x=>x.toString(16).padStart(2,'0')).join('');
    if(!create && (!/^[a-f0-9]{36}$/.test(raw)||raw!==checked)){
      $('syncStatus').textContent='Kod noto‘g‘ri. Birinchi qurilmadagi kodni to‘liq kiriting.';
      return;
    }
    const code=checked.match(/.{6}/g).join('-');
    localStorage.setItem(syncKey,code);
    $('pairCode').value='';
    connectDevices(code);
  }catch{$('syncStatus').textContent='Kod saqlanmadi. Brauzer xotirasini tekshiring.';}
}
$('createCode').onclick=()=>pair(true);
$('join').onclick=()=>pair(false);
$('retry').onclick=()=>location.reload();
$('leave').onclick=()=>{
  if(!confirm('Shu qurilmani uzasizmi? Belgilar brauzerda qoladi. Qayta ulanish uchun kod kerak.'))return;
  localStorage.removeItem(pendingKey);
  localStorage.removeItem(syncKey);
  location.reload();
};
window.addEventListener('storage',e=>{if(e.key===syncKey||e.key===null)location.reload();});
try{const code=localStorage.getItem(syncKey);if(code)connectDevices(code);}catch{}
