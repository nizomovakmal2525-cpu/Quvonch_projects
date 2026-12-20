import {ideaStore} from './idea-sync.js?v=3';
import {near} from './idea-engine.js';
const tabs={home:'Umumiy',viral:'Viral videolar',channels:'Kanallar',tracked:'Kuzatuv',analysis:'AI tahlil',
  chances:'Imkoniyatlar',compare:'Solishtirish',ideas:'G‘oyalar',stars:'Sevimlilar',daily:'Hisobotlar'};
const kinds={video:'Video tahlili',channel:'Kanal tahlili',ideas:'10 ta g‘oya',compare:'Solishtirish'};
const el=(tag,text='',cls='')=>Object.assign(document.createElement(tag),{textContent:text,className:cls});
const btn=(label,fn,cls='')=>Object.assign(el('button',label,cls),{type:'button',onclick:fn});
const fmt=n=>n==null?'—':n.toLocaleString('uz-UZ',{maximumFractionDigits:1});
const diff=n=>n>0?'+'+fmt(n):fmt(n);
const when=t=>new Date(t*1000).toLocaleString('uz-UZ',{timeZone:'Asia/Tashkent',dateStyle:'short',timeStyle:'short'});
const link=(s,url)=>Object.assign(el('a',s),{href:'https://www.youtube.com/'+url,target:'_blank',rel:'noopener noreferrer'});
const plain=t=>t.replace(/\*\*/g,'').replace(/^#+ +/gm,'');
const levels=['Past','O‘rtacha','Yaxshi','Yuqori','Viral'];
export function channelRef(value){
  let raw=value.trim();
  if(/^(?:https?:\/\/)?(?:(?:www|m)\.)?youtube\.com\//i.test(raw)){
    const path=decodeURIComponent(new URL(/^https?:/i.test(raw)?raw:'https://'+raw).pathname).split('/').filter(Boolean);
    raw=path[0]==='channel'?path[1]:path[0]==='user'&&path[1]?path[1]:path[0]==='c'&&path[1]?'~'+path[1]:path[0]?.startsWith('@')?path[0]:'';
  }
  if(!raw||raw.length>100)return '';
  return /^(?:UC[\w-]{22}|[@~]?[\p{L}\p{N}_.·-]{1,100})$/u.test(raw||'')?raw:'';
}
function chart(history,column=1){
  const points=history.filter(p=>p[column]!=null);
  if(points.length<2)return el('small','Grafik uchun keyingi o‘lchov kutilmoqda.');
  const vals=points.map(p=>p[column]),lo=Math.min(...vals),hi=Math.max(...vals);
  const first=points[0][0],last=points.at(-1)[0];
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),line=document.createElementNS(ns,'polyline');
  svg.setAttribute('viewBox','0 0 320 48');
  line.setAttribute('points',points.map(([time],i)=>[2+316*(time-first)/Math.max(1,last-first),44-40*(vals[i]-lo)/Math.max(1,hi-lo)].join(',')).join(' '));
  svg.append(line);
  const box=el('div','','rvGraph');
  box.append(svg,el('small',when(first)+' · '+fmt(vals[0])+' → '+fmt(vals.at(-1))+' · '+when(last)));
  return box;
}
export function setup(vault,catalog,production){
  const guest=!!vault.reader,d=el('dialog','','rv');
  d.id='rivals';
  d.setAttribute('aria-label','Raqobatchilar');
  d.innerHTML=`<div class="rvHead"><div><small>QUVONCH STUDIO / YOUTUBE</small><h2>Raqobatchilar</h2></div><button id="rvRefresh">↻ Yangilash</button><button id="rvClose" aria-label="Yopish">×</button></div>
  <div class="rvNav"></div><div class="rvState"></div><div role="status" class="rvNotice"></div>
  <div class="rvFilters"><input type="search" placeholder="Kanal yoki video qidirish" aria-label="Qidirish">
  <select aria-label="Davr" id="rvPeriod"><option value="720">30 kun</option><option value="168">7 kun</option><option value="48">48 soat</option><option value="24">24 soat</option></select>
  <select aria-label="Saralash" id="rvSort"></select><select aria-label="Kategoriya" id="rvCategory"></select></div>
  <div class="rvMain"></div>`;
  document.body.append(d);
  const $=s=>d.querySelector(s),main=$('.rvMain'),search=$('input'),period=$('#rvPeriod'),sort=$('#rvSort'),cat=$('#rvCategory');
  let s,store,tab='home',selected='',detail='',limit=18,busy=false,ideas,focus='';
  const note=t=>$('.rvNotice').textContent=t;
  const rows=()=>Object.values(s.videos).filter(v=>v.channel!==s.own);
  const channels=()=>Object.values(s.channels).filter(c=>c.id!==s.own);
  const find=(text)=>text.toLowerCase().includes(search.value.trim().toLowerCase());
  const command=id=>store?.rows.get(id);
  const stars=vid=>command('star:'+vid)?.active??s.favorites.includes(vid);
  function follows(){
    const map=new Map(Object.entries(s.following));
    if(store)for(const c of store.rows.values()){
      if(!c.id.startsWith('follow:'))continue;
      const ref=c.id.slice(7);
      if(!c.active)map.delete(ref);
      else if(!map.has(ref))map.set(ref,ref in s.channels?ref:'');
    }
    return map;
  }
  const refOf=id=>[...follows()].find(([,cid])=>cid===id)?.[0];
  async function act(fn){
    if(busy)return;
    busy=true;d.setAttribute('aria-busy','true');
    try{await fn();}catch{note('Amal bajarilmadi. Internetni tekshiring va yangilang.');}
    finally{busy=false;d.removeAttribute('aria-busy');}
  }
  function go(key,keep=false){
    tab=key;limit=18;detail='';focus='';
    if(!keep){search.value='';period.value='720';cat.value='';}
    const opts=key==='channels'||key==='tracked'?{growth:'Kunlik o‘sish',subs:'Obunachilar',week:'Haftalik obunachilar',average:'O‘rtacha ko‘rish',total:'Jami ko‘rish'}:
      {score:'Viral Score',top:'90+ ball',speed:'Eng tez o‘sish',views:'Ko‘p ko‘rilgan',at:'Eng yangi',small:'Kichik kanal · katta natija'};
    sort.replaceChildren(...Object.entries(opts).map(([k,l])=>new Option(l,k)));
    draw();d.scrollTop=0;
  }
  async function write(id,active=true){
    if(guest||!store)return;
    await act(async()=>{
      note('Yuborilmoqda…');
      const ok=await store.save([{...command(id),id,active}]);
      draw();
      note(ok?'Saqlandi. Server odatda 10 daqiqada tekshiradi.':'Qurilmada saqlandi. Aloqa tiklanganda yangilang.');
    });
  }
  function request(kind,id){
    const key=kind+':'+id,result=s.results[key],c=command(key);
    const pending=c&&Date.now()-c.changed<172800000&&c.version!==result?.version;
    const label=kind==='ideas'?'10 ta g‘oya yaratish':'Gemini tahlili';
    const b=btn(pending?'Navbatda':result?'Natijani ko‘rish':label,()=>{
      if(result){go(kind==='ideas'?'ideas':'analysis');focus=key;draw();}
      else write(key);
    },'rvAI');
    b.disabled=!!pending&&!result;
    return b;
  }
  function followButton(id){
    const ref=refOf(id);
    return btn(ref?'Kuzatishni to‘xtatish':'+ Kuzatish',()=>write('follow:'+(ref||id),!ref));
  }
  function title(t){main.append(el('h3',t));}
  function group(list,card){
    const grid=el('div','','rvGrid');
    for(const v of list.slice(0,limit))grid.append(card(v));
    main.append(grid);
    if(!list.length)main.append(el('p','Mos ma’lumot topilmadi.','rvEmpty'));
    if(list.length>limit)main.append(btn('Yana ko‘rsatish · '+(list.length-limit),()=>{limit+=18;draw();}));
  }
  function video(v){
    const card=el('article'),c=s.channels[v.channel],head=el('div','','rvThumb');
    const a=link('','watch?v='+v.id);
    const img=Object.assign(el('img'),{alt:v.title,loading:'lazy',referrerPolicy:'no-referrer'});
    const fallback=el('span','▶  '+v.category,'rvFallback');
    img.onerror=()=>img.remove();
    img.onload=()=>fallback.remove();
    a.append(fallback,img);
    img.src='https://i.ytimg.com/vi/'+v.id+'/mqdefault.jpg';
    const level=levels[[25,50,75,90].filter(n=>v.score>=n).length];
    head.append(a,el('b',v.score+' / 100 · '+level,'rvScore'),el('span',v.seconds+' s'));
    card.append(head,link(v.title,'watch?v='+v.id),btn(c.name,()=>{go('channels');detail=c.id;draw();},'rvChannel'),
      el('small',v.category+' · '+when(v.at)),
      el('strong',fmt(v.views)+' ko‘rish  ·  '+(v.speed==null?'O‘sish kutilmoqda':diff(v.speed)+'/soat')),
      el('small','Layk '+fmt(v.likes)+' · Izoh '+fmt(v.comments)+' · Obunachi '+fmt(c.subs)));
    const details=el('details');
    details.append(el('summary','Ko‘rishlar tarixi'),chart(v.history));
    if(v.speed!=null)details.append(el('small','Oxirgi ikki o‘lchov oralig‘i '+fmt((v.history.at(-1)[0]-v.history.at(-2)[0])/60)+' daqiqa'));
    card.append(details);
    if(!guest){
      const bar=el('div','','rvBar');
      bar.append(btn(stars(v.id)?'★ Saqlangan':'☆ Saqlash',()=>write('star:'+v.id,!stars(v.id))),request('video',v.id),request('ideas',v.id));
      card.append(bar);
    }
    return card;
  }
  function channel(c){
    const card=el('article');
    card.append(link(c.name+' ↗','channel/'+c.id),el('strong',fmt(c.subs)+' obunachi'),
      el('small',fmt(c.total)+' jami ko‘rish · '+fmt(c.count)+' video'),
      el('p','24 soat · '+diff(c.growth)+' ko‘rish   /   7 kun · '+diff(c.week)+' obunachi'),
      el('small','Namuna · '+c.n+' ta · o‘rtacha '+fmt(c.average)+' ko‘rish'),
      el('small','30 kunda kuniga '+fmt(Math.round(c.n/30*10)/10)+' ta · '+(c.leading||'—')));
    const bar=el('div','','rvBar');
    if(detail!==c.id)bar.append(btn('Videolar',()=>{detail=c.id;search.value='';draw();d.scrollTop=0;}));
    bar.append(btn('Solishtirish',()=>{selected=c.id;go('compare');}));
    if(!guest)bar.append(followButton(c.id),request('channel',c.id));
    card.append(bar);
    return card;
  }
  function compare(){
    const list=channels().sort((a,b)=>b.n-a.n);
    if(!list.length)return;
    if(!selected||!s.channels[selected])selected=list[0].id;
    const select=el('select');
    select.setAttribute('aria-label','Raqib kanal');
    for(const c of list)select.add(new Option(c.name,c.id));
    select.value=selected;select.onchange=()=>{selected=select.value;draw();};
    main.append(select);
    const ours=s.channels[s.own],other=s.channels[selected],table=el('table');
    for(const [label,k] of [['Kanal','name'],['Obunachilar','subs'],['Jami ko‘rish','total'],['7 kun · obunachilar','week'],
      ['24 soat · ko‘rish','growth'],['Namuna · 30 kun','n'],['O‘rtacha vaqt (s)','length'],['O‘rtacha ko‘rish','average'],['Layklar (%)','likeRate'],['Ko‘p uchraydigan mavzu','leading']]){
      const tr=el('tr');
      tr.append(el('th',label),... [ours,other].map(c=>el('td',fmt(c[k]))));
      table.append(tr);
    }
    main.append(table);
    if(!guest)main.append(request('compare',other.id));
  }
  function tracking(){
    if(!guest){
      const f=el('form','','rvBar'),inp=el('input');
      inp.placeholder='@kanal yoki youtube.com/@kanal';inp.required=true;
      inp.setAttribute('aria-label','Kanal manzili');
      f.append(inp,el('button','+ Kuzatish','rvAI'));
      f.onsubmit=e=>{
        e.preventDefault();
        let ref;
        try{ref=channelRef(inp.value);}catch{}
        if(!ref)return note('YouTube kanal havolasini tekshiring.');
        if(follows().size>=40)return note('Avval bir kanalni kuzatuvdan olib tashlang. Limit 40 ta.');
        write('follow:'+ref);
      };
      main.append(f);
    }
    for(const [ref,id] of follows())if(!s.channels[id]){
      const row=el('div','','rvBar');
      row.append(el('p',ref+(id===null?' · Kanal topilmadi':' · Tekshirilmoqda')));
      if(!guest)row.append(btn('Olib tashlash',()=>write('follow:'+ref,false)));
      main.append(row);
    }
  }
  function opportunities(videos){
    const stats=new Map();
    for(const v of videos){
      const g=stats.get(v.category)||{n:0,score:0,pace:0,count:0};
      g.n++;g.score+=v.score;
      if(v.speed!=null){g.pace+=v.speed;g.count++;}
      stats.set(v.category,g);
    }
    const picks=[...stats].sort((a,b)=>(b[1].score/b[1].n-a[1].score/a[1].n)||a[1].n-b[1].n);
    title('Kam uchraydigan mavzular');
    const rare=picks.filter(([,g])=>g.n<=videos.length/Math.max(1,picks.length));
    for(const [name,g] of rare.slice(0,4))main.append(btn(name+' · '+g.n+' ta · '+Math.round(g.score/g.n)+' ball · '+(g.count?diff(g.pace/g.count)+'/soat':'o‘sish kutilmoqda'),()=>{go('viral');cat.value=name;draw();}));
    if(picks.length>1)main.append(el('p','Mavzularni birlashtirib ko‘ring · '+picks[0][0]+' × '+(rare.find(x=>x[0]!==picks[0][0])||picks[1])[0]));
    title('Yangi o‘sayotgan videolar');
    group(videos.filter(v=>v.speed>0&&s.updated-v.at<7*86400).sort((a,b)=>b.speed-a.speed).slice(0,6),video);
    title('100 minggacha obunachi · ko‘rishlar obunachilardan ko‘p');
    group(videos.filter(small).sort((a,b)=>ratio(b)-ratio(a)),video);
  }
  const ratio=v=>v.views/Math.max(1,s.channels[v.channel].subs);
  const small=v=>s.channels[v.channel].subs!=null&&s.channels[v.channel].subs<=100000&&ratio(v)>1;
  async function useIdeas(result,items,create){
    if(guest)return;
    await act(async()=>{
      note('Takroriy mavzular tekshirilmoqda…');
      ideas??=await ideaStore(vault.sync);
      await ideas.refresh();
      const all=[...ideas.rows.values()],fresh=[],batch=[];
      for(const item of items){
        const prior=all.find(x=>x.title===item.title&&x.link===result.ref&&x.brief);
        if(prior){batch.push(prior);continue;}
        if(near(item.title,[...catalog(),...all,...fresh]))continue;
        const r={id:crypto.randomUUID(),created:Date.now(),title:item.title,uz:item.uz,hook:item.hook,
          script:'',description:'',tags:'',hashtags:'',facts:'',shots:'',seconds:55,brief:true,mode:'Raqobatchilar',
          status:'new',category:s.videos[result.ref]?.category||'Farazlar',source:s.videos[result.ref]?.title||'YouTube',
          link:result.ref,engine:'Gemini',favorite:false};
        fresh.push(r);batch.push(r);
      }
      if(!batch.length)return note('Shunga o‘xshash mavzu allaqachon bor.');
      if(fresh.length&&!await ideas.save(fresh))return note('G‘oyalar qurilmada qoldi. Internetni tekshirib, yana saqlang.');
      if(!create)return note(fresh.length+' ta yangi g‘oya saqlandi. '+(items.length-fresh.length)+' ta takror o‘tkazib yuborildi.');
      if(!confirm(batch.length+' ta ssenariyni Gemini navbatiga yuborasizmi? Ovoz uchun alohida tasdiq kerak. Videolar faqat kutubxonaga saqlanadi.'))return note('Yaratish bekor qilindi.');
      await production.fromRivals(batch);
      if(document.querySelector('#production').open)d.close();
      else note('Buyurtmani video panelida tekshiring.');
    });
  }
  function results(){
    const entries=tab==='daily'?s.reports:s.results;
    const keys=new Set(Object.keys(entries));
    if(store&&tab!=='daily')for(const k of store.rows.keys())if(k.split(':')[0] in kinds)keys.add(k);
    const sorted=[...keys].filter(k=>tab==='daily'||(tab==='ideas')===k.startsWith('ideas:'))
      .sort((a,b)=>a===focus?-1:b===focus?1:(command(b)?.changed||entries[b].at*1000)-(command(a)?.changed||entries[a].at*1000));
    if(!sorted.length)main.append(el('p',tab==='daily'?'Hisobot hali tayyor emas.':guest?'Natijalar hali yo‘q.':'Viral videolar yoki Kanallar bo‘limidan Gemini tugmasini bosing.','rvEmpty'));
    for(const key of sorted){
      const r=entries[key],id=r?.ref||key.split(':')[1],kind=r?.kind||key.split(':')[0];
      const card=el('article','','rvReport');
      const pending=command(key)&&Date.now()-command(key).changed<172800000&&command(key).version!==r?.version;
      card.append(el('small',kind==='daily'?key+' · '+r.channels+' kanal · '+r.videos+' video':kinds[kind]+' · '+(r?when(r.at):'Navbatda')));
      if(id)card.append(el('h3',s.videos[id]?.title||s.channels[id]?.name||id));
      if(pending)card.append(el('p',store.waiting(command(key).version)?'Qurilmada saqlangan':'Gemini javobi kutilmoqda…'));
      if(r?.error)card.append(el('p',r.error));
      if(r?.text){
        if(kind==='video')card.append(el('small',r.watched?'Video va ochiq statistika':'Faqat ochiq statistika va sarlavha'));
        card.append(el('p',plain(r.text)));
      }
      if(r?.ideas){
        if(!guest){
          const bar=el('div','','rvBar');
          bar.append(btn('Hammasini saqlash',()=>useIdeas(r,r.ideas,false)),btn('10 ta video yaratish',()=>useIdeas(r,r.ideas,true),'rvAI'));
          card.append(bar);
        }
        for(const v of r.ideas){
          const item=el('div','','rvIdea');
          item.append(el('b',v.title),el('small',v.uz),el('p',v.hook));
          if(!guest)item.append(btn('G‘oyalarga saqlash',()=>useIdeas(r,[v],false)),btn('Video yaratish',()=>useIdeas(r,[v],true),'rvAI'));
          card.append(item);
        }
      }
      if(!guest&&!pending&&kind!=='daily')card.append(btn('Gemini bilan qayta ishlash',()=>write(key)));
      main.append(card);
    }
  }
  function draw(){
    if(!s)return;
    const channelTab=['channels','tracked'].includes(tab);
    $('.rvFilters').hidden=!['viral','channels','tracked','stars','chances'].includes(tab);
    period.hidden=cat.hidden=channelTab&&!detail;
    period.options[0].text=tab==='stars'?'Barcha davr':'30 kun';
    sort.hidden=!!detail||tab==='chances';
    for(const button of $('.rvNav').children)button.setAttribute('aria-pressed',button.dataset.tab===tab);
    main.replaceChildren();
    const videos=rows().filter(v=>(tab==='stars'&&period.value==='720'||v.at>=s.updated-Number(period.value)*3600)&&(!cat.value||cat.value===v.category)
      &&find(v.title+' '+s.channels[v.channel].name));
    const ordered=(items,k)=>items.sort((a,b)=>(b[k]??-Infinity)-(a[k]??-Infinity)||(b.views??b.n)-(a.views??a.n));
    if(tab==='home'){
      const metrics=el('div','','rvMetrics');
      const all=rows(),counts=[[channels().length,'Kanallar','channels'],[all.length,'Qisqa videolar','viral'],
        [all.filter(v=>v.score>=90).length,'90+ ball','viral'],[follows().size,'Kuzatuvda','tracked']];
      for(const [n,label,key] of counts){
        const b=btn('',()=>{go(key);if(label==='90+ ball'){sort.value='top';draw();}});b.append(el('b',fmt(n)),el('span',label));metrics.append(b);
      }
      main.append(metrics);
      const last=Object.values(s.reports).sort((a,b)=>b.at-a.at)[0];
      if(last?.text){
        const lead=el('article','','rvLead');
        lead.append(el('small','✦ GEMINI  /  '+when(last.at)),el('p',plain(last.text).slice(0,300)+(last.text.length>300?'…':'')),btn('To‘liq hisobot →',()=>go('daily')));
        main.append(lead);
      }
      title('Eng yuqori Viral Score');
      group(ordered(all,'score').slice(0,3),video);
      title('Tez o‘sayotgan kanallar');
      const growing=ordered(channels().filter(c=>c.growth!=null),'growth');
      if(growing.length)group(growing.slice(0,3),channel);
      else main.append(el('p','Kunlik reyting uchun 24 soatlik kuzatuv kerak.'));
    }else if(channelTab){
      if(detail&&s.channels[detail]){
        const c=s.channels[detail];
        main.append(btn('← Kanallar',()=>go(tab)),channel(c));
        title('Obunachilar');main.append(chart(c.history));title('Jami ko‘rishlar');main.append(chart(c.history,2));
        const items=videos.filter(v=>v.channel===detail);
        const topics=new Map();
        for(const v of items)topics.set(v.category,(topics.get(v.category)||0)+v.views);
        title('Mavzular · jami ko‘rish');
        main.append(el('p',[...topics].sort((a,b)=>b[1]-a[1]).map(([k,n])=>k+' '+fmt(n)).join('   /   ')));
        title('Eng ko‘p ko‘rilgan videolar');
        group(ordered(items,'views'),video);
      }else{
        if(tab==='tracked')tracking();
        const followed=new Set(follows().values());
        group(ordered(channels().filter(c=>find(c.name)&&(tab==='channels'||followed.has(c.id))),sort.value),channel);
      }
    }else if(tab==='compare')compare();
    else if(tab==='chances')opportunities(videos);
    else if(tab==='stars'||tab==='viral'){
      const list=tab==='stars'?videos.filter(v=>stars(v.id)):videos;
      if(sort.value==='speed'&&!list.some(v=>v.speed!=null))main.append(el('p','Tezlik uchun kamida ikkita o‘lchov kerak.'));
      group(sort.value==='top'?ordered(list.filter(v=>v.score>=90),'score'):sort.value==='small'?list.filter(small).sort((a,b)=>ratio(b)-ratio(a)):ordered(list,sort.value),video);
    }else results();
    const info=el('details','','rvInfo');
    info.append(el('summary','Manba va hisoblash usuli'),el('p','YouTube Data API · Inglizcha 6 yo‘nalishdagi qidiruv va tanlangan kanallarning so‘nggi 50 videosi. 180 soniyagacha bo‘lgan ochiq videolar. Shorts ekanligi kafolatlanmaydi. Vaqt Toshkent bo‘yicha. 30 kunlik namuna kanalning barcha yuklamalarini qamramasligi mumkin. Obunachilar soni yaxlitlangan. “—” ma’lumot yetarli emasligini bildiradi.'),
      el('p','Viral Score · tezlik 40, yangilik 15, kanal hajmiga nisbatan ko‘rish 25, layklar 12, izohlar 8 ball. Birinchi o‘lchovda tezlik o‘rniga e’lon qilinganidan beri o‘rtacha sur’at ishlatiladi. Yetishmagan mezonlar chiqarilib, ball 100 ga keltiriladi. Bu Studio bahosi. Gemini xulosalari va kam raqobat haqidagi taxminlar tanlangan namunaga asoslanadi.'));
    main.append(info);
  }
  async function refresh(){
    note('Ma’lumotlar olinmoqda…');
    const read=async()=>{
      const bytes=await vault.read('films/rivals.bin');
      const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
      return new Response(stream).json();
    };
    const sync=async()=>{
      if(guest)return true;
      store??=await ideaStore('rivals:'+vault.sync);
      return store.refresh();
    };
    const [data,ok]=await Promise.all([read(),sync().catch(()=>false)]);
    s=data;
    const old=cat.value;
    cat.replaceChildren(new Option('Barcha mavzular',''),...[...new Set(rows().map(v=>v.category))].sort().map(k=>new Option(k,k)));
    cat.value=old;
    $('.rvState').textContent=when(s.updated)+' · Har soatda statistika, har kuni qidiruv va hisobot. '+(guest?'Faqat ko‘rish':'Gemini so‘rovlari navbat orqali bajariladi.');
    note(ok?'':'Sinxronlash cheklangan. Saqlangan hisobot ochildi.');
    if(!sort.options.length)go('home');else draw();
  }
  for(const [key,label] of Object.entries(tabs)){
    const b=btn(label,()=>go(key));b.dataset.tab=key;$('.rvNav').append(b);
  }
  for(const input of [search,period,sort,cat])input.oninput=()=>{limit=18;draw();};
  $('#rvClose').onclick=()=>d.close();
  $('#rvRefresh').onclick=()=>act(refresh);
  $('.rvFilters').hidden=true;
  window.addEventListener('online',()=>{if(store?.waiting())act(refresh);});
  setInterval(()=>{
    if(d.open&&!document.hidden&&!d.querySelector('input:focus,select:focus,details[open]'))act(refresh);
    else if(store?.waiting()&&!busy)store.refresh().catch(()=>{});
  },120000);
  return async()=>{d.showModal();await act(refresh);};
}
