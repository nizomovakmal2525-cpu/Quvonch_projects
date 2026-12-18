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
let marks=new Set(), catalog=[], visible=[], active, favorites=false, timer, busy=false;
try {marks=new Set(JSON.parse(localStorage.getItem(key)||'[]'));} catch {}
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
  const pos=visible.indexOf(v);
  $('watch').hidden=!v;
  $('empty').hidden=!!v;
  if(!v){
    video.pause();
    $('empty').querySelector('p').textContent=favorites&&!marks.size?'Xatcho‘p tugmasi bilan videolarni saqlang.':'Qidiruv yoki filtrni o‘zgartiring.';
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
function list(prefer=active?.src){
  $('home').setAttribute('aria-pressed',!favorites);
  $('saved').setAttribute('aria-pressed',favorites);
  const query=norm($('query').value).trim().split(/\s+/);
  const pack=$('pack').value, lang=$('lang').value;
  const order=$('order').value;
  visible=catalog.filter(v=>(!favorites||marks.has(v.src))&&(!lang||v.language===lang)&&
    (!pack||String(v.pack)===pack)&&query.every(word=>v.search.includes(word)));
  if(order==='old') visible.reverse();
  if(order==='az') visible.sort((a,b)=>a.title.localeCompare(b.title));
  if(order==='length') visible.sort((a,b)=>b.seconds-a.seconds);
  $('filter').classList.toggle('on',!!(pack||lang));
  $('count').textContent=catalog.length;
  $('matches').textContent=visible.length+' ta video';
  const fragment=document.createDocumentFragment();
  for(const v of visible){
    const row=el('button',undefined,'row');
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
    row.append(thumb,caption);
    row.title=v.title;
    row.onclick=()=>enter(v);
    fragment.append(row);
  }
  if(!visible.length) fragment.append(el('p',favorites&&!marks.size?'Saqlangan video yo‘q.':'Hech narsa topilmadi.'));
  $('list').replaceChildren(fragment);
  select(visible.find(v=>v.src===prefer)||visible[0]);
}
function clearFilters(){
  $('pack').value=$('lang').value=$('query').value='';
  $('order').value='recent';
}
function browse(star){
  favorites=star;
  clearFilters();
  if(mobile.matches){main.classList.add('browse');video.pause();}
  list();
}
$('home').onclick=()=>browse(false);
$('saved').onclick=()=>browse(true);
$('empty').querySelector('button').onclick=()=>browse(false);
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
  try{localStorage.setItem(key,JSON.stringify([...marks]));toast(marks.has(id)?'Shu brauzerda saqlandi':'Saqlanganlardan olib tashlandi');}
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
window.onhashchange=()=>{favorites=false;clearFilters();main.classList.remove('browse');list(deepLink());};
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
