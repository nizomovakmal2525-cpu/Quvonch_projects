const source='https://github.com/lemomo-ai/lemo-opuscar';
const ref='439b98af08b04400f8fd8a8dd19cd773c0c96532';
export const studioStyles=new Set(['op08','op09','op10','op11','op12','op40','op41','op44','op76','op93']);
export const methods=fetch(new URL('methods.json?v=46',import.meta.url)).then(r=>r.json()).then(rows=>{
  if(rows.length!==77||new Set(rows.map(m=>m.id)).size!==77)throw Error('catalog');
  return rows;
});
const node=(tag,text='',className='')=>Object.assign(document.createElement(tag),{textContent:text,className});
const link=(text,href)=>Object.assign(node('a',text),{href,target:'_blank',rel:'noopener noreferrer'});
const btn=(text,onclick,cls)=>Object.assign(node('button',text,cls),{type:'button',onclick});
const fmt=n=>n.toLocaleString('uz-UZ',{maximumFractionDigits:1});
export function gallery(rows,guest,load,choose,watch){
  const dialog=node('dialog','','filmDialog methodGallery');
  dialog.setAttribute('aria-label','Usullar');
  dialog.innerHTML=`<div class="filmTop"><div><small>QUVONCH STUDIO / 4.8.5</small><h2>Usullar · 77</h2></div>
  <button aria-label="Yopish">×</button></div>
  <div class="methodTools"><input type="search" aria-label="Usul qidirish" placeholder="Nom yoki asl raqam…">
  <select aria-label="Usullar toifasi"><option value="">Barcha toifalar</option></select>
  <span aria-live="polite"></span></div><div class="methodMix"></div>
  <div class="methodScroll"><div class="methodIntro"></div><div class="methodGrid"></div></div>`;
  document.body.append(dialog);
  const $=s=>dialog.querySelector(s),grid=$('.methodGrid'),category=$('select'),q=$('input'),mix=$('.methodMix');
  $('button').onclick=()=>dialog.close();
  category.add(new Option(`✦ Studio · ${studioStyles.size} uslub`,"studio"));
  for(const c of new Set(rows.map(x=>x.category)))category.add(new Option(c,c));
  const intro=$('.methodIntro');
  intro.append(link('Lemo-Opuscar by Lemomo (LemoLab)',source),' · ',link('Litsenziya',source+'/blob/'+ref+'/LICENSE'),
    node('p','Asl raqamlar saqlangan. Namunalar manba galereyasidan. Har bir yangi animatsiya matn va tanlangan yo‘riqnoma asosida qayta chiziladi. Tekshiruvdan o‘tmasa, boshqa uslubga almashmaydi.'));
  if(!guest)intro.append(node('p','Aralash video uchun 2–3 usulni ketma-ket tanlang. Ko‘rishlar har bir usulga yoziladi, Bella sarfi ularga teng bo‘linadi. Gemini xarajati kiritilmagan.'));
  let selected=[],active;
  function pick(key){
    dialog.close();
    choose(key,key==='opMix'?selected.map(x=>x.id).join(','):'');
  }
  function controls(){
    mix.replaceChildren();
    if(guest)return;
    mix.append(btn('✦ Gemini tanlasin',()=>pick('opAuto'),'filmPrimary'));
    for(const m of selected)mix.append(btn('#'+m.num+' ×',()=>toggle(m)));
    const apply=btn('Aralashtirish · '+selected.length+'/3',()=>pick('opMix'),'filmPrimary');
    apply.disabled=selected.length<2;
    mix.append(apply);
    for(const b of grid.querySelectorAll('[data-mix]')){
      const idx=selected.findIndex(x=>x.id===b.dataset.mix);
      b.disabled=idx===-1&&selected.length===3;
      b.setAttribute('aria-pressed',idx!==-1);
      b.textContent=idx===-1?'+ Aralash':(idx+1)+' ✓';
    }
  }
  function toggle(m){
    selected=selected.includes(m)?selected.filter(x=>x!==m):[...selected,m];
    controls();
  }
  function filter(){
    const term=q.value.trim().toLowerCase();
    let count=0;
    rows.forEach((m,i)=>{
      const show=(!category.value||category.value===m.category||(category.value==='studio'&&studioStyles.has(m.id)))&&
        ('#'+m.num+' '+m.id+' '+m.name+' '+m.uz+' '+m.category).toLowerCase().includes(term);
      grid.children[i].hidden=!show;
      if(show)count++;
    });
    $('.methodTools span').textContent=count?count+' / 77':'Topilmadi';
    $('.methodScroll').scrollTop=0;
    active?.pause();
  }
  q.oninput=category.onchange=filter;
  for(const [i,m] of rows.entries()){
    const card=node('article'),media=node('div','','methodMedia');
    const image=Object.assign(node('img'),{loading:'lazy',alt:m.name,referrerPolicy:'no-referrer',
      src:'https://raw.githubusercontent.com/lemomo-ai/lemo-opuscar/'+ref+'/docs/readme/cards/'+m.slug+'-poster.webp'});
    media.append(image,btn('▶ Namuna',()=>{
      active?.pause();
      const video=Object.assign(node('video'),{controls:true,playsInline:true,autoplay:true,
        src:'https://lemomo-ai.github.io/lemo-opuscar-films/'+m.slug+'.mp4'});
      video.onplay=()=>{if(active!==video)active?.pause();active=video;};
      video.onerror=()=>media.replaceChildren(link('Asl galereyada ochish ↗','https://lemomo-ai.github.io/lemo-opuscar/styles/'+m.slug+'/'));
      media.replaceChildren(video);active=video;
    }));
    const body=node('div','','methodContent');
    if(m.id==='op08'){
      body.append(node('b','✓ 4.8.1 · Ma’qullangan','studioBadge'),node('p','QV News · 120 BPM · Efir grafikasi va alohida SRT','methodStatsIntro'));
    }else if(m.id==='op09'){
      body.append(node('b','✓ 4.8.2 · Ma’qullangan','studioBadge'),node('p','Mumli qalam · Akvarel · Qo‘lyozma uslubidagi subtitrlar','methodStatsIntro'));
    }else if(m.id==='op10'){
      body.append(node('b','✓ 4.8.3 · Ma’qullangan','studioBadge'),node('p','Tabiat kundaligi · Shaffof bo‘yoq qatlamlari, qo‘lyozma izohlar va sokin musiqa','methodStatsIntro'));
    }else if(m.id==='op11'){
      body.append(node('b','✓ 4.8.4 · Ma’qullangan','studioBadge'),node('p','Impasto · Qalin moybo‘yoq, yon yorug‘lik va suvdagi akslar','methodStatsIntro'));
    }else if(m.id==='op12'){
      body.append(node('b','● 4.8.5 · Sinovda','studioBadge'),node('p','Shahar eskizi · Siyoh, akvarel va qo‘lyozma qaydlar','methodStatsIntro'));
    }else if(studioStyles.has(m.id))body.append(node('b','✦ Studio · Kodli animatsiya','studioBadge'));
    body.append(node('small',String(i+1).padStart(2,'0')+' / 77   ·   '+m.category),
      node('h3',m.uz),link('#'+m.num+' '+m.name+' ↗',source+'/blob/'+ref+'/styles/'+m.slug+'/STYLE.md'),
      link('“'+m.film+'” · '+m.author,'https://lemomo-ai.github.io/lemo-opuscar/styles/'+m.slug+'/'));
    if(['op08','op09','op10','op11','op12'].includes(m.id)){
      const editions=node('div','','newsEditions');
      editions.dataset.style=m.id;
      body.append(editions);
    }
    if(!guest){
      const actions=node('div','','methodActions');
      const add=btn('+ Aralash',()=>toggle(m));
      add.dataset.mix=m.id;
      actions.append(btn('Shu usulda yaratish',()=>pick(m.id),'filmPrimary'),add);
      body.append(node('p','Statistika kutilmoqda…','methodStats'),actions);
    }
    card.append(media,body);
    grid.append(card);
  }
  dialog.onclose=()=>active?.pause();
  return async()=>{
    document.getElementById('player').pause();
    dialog.showModal();
    filter();controls();
    const data=await load().catch(()=>null);
    for(const editions of dialog.querySelectorAll('.newsEditions')){
      editions.replaceChildren();
      for(const v of (data?.rows||[]).filter(r=>r.style===editions.dataset.style).slice(0,3)){
        editions.append(btn('▷ '+v.title,()=>{dialog.close();watch(v.src);},'editionLink'));
      }
    }
    if(guest)return;
    rows.forEach((m,i)=>{
      const stats=data?.pilot?.styleStats?.[m.id];
      const credits=(data?.rows||[]).filter(v=>v.methods?.includes(m.id)&&v.cost!=null)
        .reduce((sum,v)=>sum+Number(v.cost)/v.methods.length,0);
      grid.children[i].querySelector('.methodStats').textContent=!data||data.offline?'Ma’lumot olinmadi':
        (stats?'28 kun · '+stats.n+' video · '+fmt(stats.views)+' ko‘rish · '+stats.gained+' obunachi':'28 kun · Statistika yo‘q')+
        ' · Bella '+fmt(credits)+' kredit';
    });
  };
}
