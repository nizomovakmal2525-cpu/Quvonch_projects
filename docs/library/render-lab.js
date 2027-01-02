import {proPanel} from './web-pro.js?v=3';
const repo='nizomovakmal2525-cpu/Quvonch_projects';
const workflow='https://github.com/'+repo+'/actions/workflows/production.yml';
const download='https://raw.githubusercontent.com/'+repo+'/main/renderlab/Quvonch-Render-D.zip';
const stages={sequence:'Ultra · animatsiya',cached:'Cycles · optimallashgan',legacy:'Cycles · asl',batch:'Cycles · animatsiya',adaptive:'Adaptiv',eevee:'EEVEE',nvenc:'NVENC',x264:'x264'};
const labels={tested:'Sinov yakunlandi',queued:'Navbatda',starting:'Tayyorlanmoqda',vram:'3500 MiB bo‘sh VRAM kerak',rendering:'Render',paused:'Pauza',
  uploading:'Shifrlanmoqda va yuklanmoqda',uploaded:'Saqlanmoqda',processing:'GitHub Actions tekshirmoqda',sent:'Tayyor · Kutubxonani yangilang',stopped:'To‘xtatildi',error:'Xato · terminal va render.log ni tekshiring'};
const text=(tag,value)=>Object.assign(document.createElement(tag),{textContent:value});
const colors={amber:'Qahrabo',rose:'Anor',mint:'Yalpiz'};
const statusUrl='http://127.0.0.1:4899/queue';
const elapsed=s=>Math.floor(s/60)+' min '+(s%60).toFixed(1)+' s';
const sensors=p=>[p.temp!=null&&p.temp+' °C',p.mhz!=null&&p.mhz+' MHz',p.watts!=null&&p.watts+' W',
  p.load!=null&&p.load+'%',p.memory!=null&&p.memory+' MiB'].filter(Boolean).join(' · ');
function report(r){
  const panel=document.createElement('details');
  panel.append(text('summary','720 kadr · '+elapsed(r.seconds+(r.profile==='rtx'?r.encode:0))+' · '+(r.profile==='rtx'?'Ultra RTX':r.profile.toUpperCase())));
  if(r.benchmarkSeconds)panel.append(text('small','Avtomatik sinov · '+elapsed(r.benchmarkSeconds)+(r.resumed?'':' · Sinov, render va kodlash jami '+elapsed(r.benchmarkSeconds+r.seconds+r.encode))));
  if(r.resumed)panel.append(text('strong','Vaqt faqat oxirgi urinish uchun'));
  if(r.profile==='rtx'){
    panel.append(text('strong',r.parallel?'Render va MP4 bir vaqtda':'MP4 alohida kodlandi'));
    panel.append(text('small',stages[r.engine]+' · '+elapsed(r.seconds)+' · '+stages[r.codec]+' · Renderdan keyin '+r.encode+' s'));
    panel.append(text('small',r.trial==='passed'?'NVENC 30 kadr sinovidan o‘tdi':r.trial==='reference'?'Tezlik yoki sifat bo‘yicha x264 tanlandi':'NVENC sinovi ishlamadi · x264'));
  }else panel.append(text('small',stages[r.engine]+' · '+stages[r.codec]+' · Kodlash '+r.encode+' s'));
  if(r.switch)panel.append(text('strong',r.switch+' ta kadr tayyor bo‘lgach, tezlik pasaygani uchun Ultra tanlandi'));
  if(r.slow&&!r.switch)panel.append(text('strong','Tezlik pasayishi qayd etildi'));
  if(r.reused)panel.append(text('small','Sinovdan qayta ishlatildi · '+r.reused+' kadr'));
  panel.append(text('small',r.measured+' kadr o‘lchandi · median '+(r.median??'—')+' s'));
  panel.append(text('small','GPU maksimum · '+(sensors(r.peaks)||'Sensor ma’lumoti yo‘q')));
  const max=Math.max(1,...r.shots);
  r.shots.forEach((s,i)=>{
    const row=document.createElement('div');
    row.className='labRow';
    const bar=Object.assign(document.createElement('meter'),{min:0,max,value:s});
    const name=['Yer','Mars','Oy','Yupiter','Titan','Asteroid'][i];
    bar.setAttribute('aria-label',name);
    row.append(text('span',name),bar,text('span',s+' s'));
    panel.append(row);
  });
  return panel;
}
let code='';
export function openLab(guest,catalog,refresh,saturnLink,active){
  const box=document.createElement('dialog');
  box.className='renderLab';
  box.innerHTML=`<div class="labRow"><h2>Render Studio</h2><button data-close aria-label="Yopish">×</button></div>
    <section><small>BLENDER  /  GRAVITY LAB</small><h3>Oltita dunyoda bir sakrash</h3>
    <p>30 s · 9:16 · Bella EN · 24 fps</p></section>
    <div data-library></div>`;
  const find=q=>box.querySelector(q);
  find('[data-close]').onclick=()=>box.close();
  function films(){
    const rows=catalog().filter(v=>v.style==='orbit');
    const group=find('[data-library]');
    group.replaceChildren(text('strong','Tayyor videolar · '+rows.length));
    for(const row of rows.slice(0,8)){
      const link=text('button','▷ '+new Date(row.created).toLocaleString('uz-UZ'));
      link.onclick=()=>{box.close();location.hash=encodeURIComponent(row.src);window.onhashchange();};
      group.append(link);
      if(row.renderStats&&!guest)group.append(report(row.renderStats));
    }
  }
  films();
  document.body.append(box);
  box.showModal();
  if(guest){
    proPanel(box,catalog,active);
    box.append(text('p','Domenus · Faqat ko‘rish'));
    box.onclose=()=>box.remove();
    return;
  }
  if(saturnLink){
    const launch=document.createElement('div');
    launch.className='saturnCard';
    launch.append(text('strong','Saturn · 1080p · 5:00'),
      text('p','Saturn-Control.exe faylini oching. 1 — Balanced (CPU 35%), 2 — Ultra RTX (CPU 65%). 10 soniyadan keyin Balanced boshlanadi. Ikkala rejimda ham 1080p, 24 fps. Tayyor video Long bo‘limiga yuboriladi.'),
      saturnLink());
    box.querySelector('section').before(launch);
  }
  const form=document.createElement('div');
  form.innerHTML=`<details><summary>Windows agentini ulash</summary>
    <p><a href="${download}">GPU Turbo Pro · D disk ZIP ↓</a> faylini to‘liq chiqaring. Python, Blender, FFmpeg va GitHub CLI kerak.</p>
    <p>Start.cmd ni oching. Terminaldagi kodni shu kompyuterda kiriting. Roblox Studio plagini va yo‘riqnoma ZIP ichida.</p></details>
    <div class="labRow"><input type="password" autocomplete="off" aria-label="Ulanish kodi" placeholder="Agent kodi"><button data-connect>Ulash</button></div>
    <output role="status">Agent ulanmagan</output><div data-stats></div>
    <fieldset disabled><div class="labRow">
    <select aria-label="Render qurilmasi"><option value="gpu">Local GPU</option><option value="auto">Avtomatik</option><option value="cloud">GitHub CPU</option></select>
    <select aria-label="Robot rangi" data-color><option value="amber">Qahrabo</option><option value="mint">Yalpiz</option><option value="rose">Anor</option></select></div>
    <div data-panel hidden>
      <strong>GPU Turbo Pro · 1080 × 1920</strong>
      <div class="labRow"><select data-profile aria-label="GPU rejimi"><option value="rtx">Ultra RTX</option><option value="pro">Turbo Pro</option><option value="ultra">Ultra</option><option value="balanced">Balanced</option><option value="turbo">Turbo</option></select>
      <button data-test>30 kadrni sinash</button></div>
      <small data-caption>6 sahna · bir xil 30 kadr har bir usulda tekshiriladi. Sinov hech qayerga yuklanmaydi.</small>
      <small data-hint></small>
    </div>
    <button data-add>+ Render navbatiga qo‘shish</button></fieldset>
    <small>Shu ssenariyning rangli varianti · 0 Vibi krediti. Faqat kutubxonaga saqlanadi.</small>
    <div data-jobs></div><a href="${workflow}" target="_blank" rel="noopener">GitHub Actions holati ↗</a>`;
  box.append(form);
  const info=find('output'),connect=find('[data-connect]'),input=find('input'),controls=find('fieldset');
  const device=find('select'),profile=find('[data-profile]'),color=find('[data-color]');
  const web=proPanel(box,catalog,active,call);
  web.pair.append(input.parentElement,info,find('[data-stats]'));
  let current;
  function options(){
    const local=device.value==='gpu'&&current?.turbo;
    find('[data-panel]').hidden=!local;
    const rtxOption=profile.querySelector('[value=rtx]');
    rtxOption.hidden=rtxOption.disabled=!current?.ultraRTX;
    if(!current?.ultraRTX&&profile.value==='rtx')profile.value='ultra';
    const proOption=profile.querySelector('[value=pro]');
    proOption.hidden=proOption.disabled=!current?.pro;
    if(!current?.pro&&profile.value==='pro')profile.value='ultra';
    const tested=current?.items.some(j=>j.color===color.value&&j.status==='tested'&&j.report?.reference?.length);
    find('[data-test]').disabled=!current?.gpu||!current?.blender;
    if(local&&profile.value==='rtx'){
      find('[data-test]').hidden=true;
      find('[data-caption]').textContent='1080 × 1920 · 24 fps · Ultra Cycles';
      find('[data-hint]').textContent='Dastlabki 30 kadrda NVENC va x264 solishtiriladi. Render davomida MP4 ham tayyorlanadi.';
      find('[data-add]').textContent='Ultra RTX renderini boshlash';
      return;
    }
    const auto=local&&current.autoTest&&profile.value==='pro';
    find('[data-test]').hidden=!!auto;
    find('[data-caption]').textContent=auto?'1. 30 kadrli sinov  →  2. Usul tanlash  →  3. 720 kadrli render':'6 sahna · bir xil 30 kadr har bir usulda tekshiriladi. Sinov hech qayerga yuklanmaydi.';
    find('[data-add]').textContent=auto?'Avtomatik sinov va renderga qo‘shish':'+ Render navbatiga qo‘shish';
    find('[data-hint]').textContent=auto?'Har yangi ishda 3 ta Cycles usuli solishtiriladi. Sifat mos kelsa va vaqt kamida 3% qisqarsa, eng tez usul tanlanadi.':profile.value==='ultra'?'Ultra · asl Cycles va x264':!tested?'Avval shu rangni sinang. Natijasiz asl sozlamalar ishlaydi.':profile.value==='pro'?'Pro · sinov kadrlari saqlanadi. Tezlik tushsa Ultra davom ettiradi.':profile.value==='balanced'?'Balanced · faqat aynan mos kadrlar va x264':'Turbo · sifat tekshiruvidan o‘tgan eng tez usul';
  }
  device.onchange=profile.onchange=color.onchange=options;
  let sending=false,loaded=false;
  async function call(action='status',args={},video=null){
    if(!code)return false;
    if(sending){
      if(action==='status')return false;
      while(sending&&box.open)await new Promise(resolve=>setTimeout(resolve,100));
      if(!box.open)return false;
    }
    sending=true;
    connect.disabled=true;
    try{
      const meta=new TextEncoder().encode(JSON.stringify({action,...args}));
      const size=new DataView(new ArrayBuffer(4));
      size.setUint32(0,meta.length);
      const response=await fetch(statusUrl,{method:'POST',headers:{'Content-Type':video?'application/octet-stream':'application/json','X-Studio-Code':code},
        body:video?new Blob([size,meta,video]):meta,signal:AbortSignal.timeout(video?120000:10000),redirect:'error',credentials:'omit'});
      if(!response.ok)throw Error(String(response.status));
      const state=await response.json();
      web.update(state);current=state;options();loaded=true;
      controls.disabled=false;
      info.textContent='● Ulangan · '+(state.blender?'Blender tayyor':'Blender topilmadi');
      if(!state.ultraRTX) info.textContent+=' · Ultra RTX uchun Windows agentini yangilang';
      const gpu=state.gpu;
      find('[data-stats]').textContent=gpu?gpu.name+' · '+gpu.usage+'% · '+gpu.temp+' °C · '+gpu.free+' / '+gpu.total+' MiB bo‘sh':'NVIDIA topilmadi · Cloud rejimi mavjud';
      const list=find('[data-jobs]');
      const expanded=new Set([...list.querySelectorAll('details[open]')].map(e=>e.parentElement.dataset.id));
      list.replaceChildren();
      for(const j of [...state.items].reverse()){
        const card=document.createElement('article');
        const done=catalog().some(r=>r.id===j.id);
        const retry=j.status==='error'&&j.summary&&!j.uploaded&&!done;
        const problem=j.reason||(retry?'Video tayyor. GitHub’ga yuklash amalga oshmadi':labels.error);
        card.append(text('strong',colors[j.color]+' · '+(done?'Tayyor':j.status==='error'?problem:labels[j.status])));
        if(retry&&!state.retryUpload)card.append(text('small','MP4 faylini qayta kodlamasdan yuborish uchun Windows agentini yangilang.'));
        card.dataset.id=j.id;
        if(j.summary){
          const panel=report(j.summary);
          panel.open=expanded.has(j.id);
          card.append(panel);
        }else{
          if(j.sensors&&j.status==='rendering')card.append(text('small',sensors(j.sensors)));
          if(j.piped&&j.status==='rendering')card.append(text('small','MP4 · '+stages[j.codec]+' · '+j.piped+' / 720 kadr uzatildi'));
          if(j.last!=null)card.append(text('small','Oxirgi kadr · '+j.last.toFixed(3)+' s'));
          if(j.slow&&!j.switch)card.append(text('strong','Tezlik pasayishi aniqlandi'));
          if(j.switch)card.append(text('strong','Tezlik pasaydi · Ultra davom etmoqda'));
        }
        const total=j.test||j.testing?30:720;
        if(j.testing&&!j.test)card.append(text('strong','Avtomatik sinov · '+(['legacy','cached','batch'].indexOf(j.stage)+1)+'/3'));
        if(j.stage)card.append(text('small',(j.test||j.testing?'Sinov · ':'')+stages[j.stage]+(j.codec?' · '+stages[j.codec]:'')));
        if(j.report){
          const r=j.report;
          if(r.device)card.append(text('small','Cycles · '+r.device));
          const gain=100*(1-r.rows[r.engine].seconds/r.rows.legacy.seconds);
          card.append(text('strong',(r.automatic?'Sinov tanlovi · ':'Turbo · ')+stages[r.engine]+' + '+stages[r.codec]));
          card.append(text('small',gain>0?'30 kadr sinovida vaqt '+gain.toFixed(1)+'% qisqardi':'Asl render saqlandi'));
          for(const [k,v] of Object.entries({...r.rows,...r.codecs})){
            card.append(text('small',stages[k]+' · '+(v.error?'Ishlamadi':v.seconds+' s · '+(v.exact?'Bir xil':'min SSIM '+v.minimum.toFixed(6)))));
          }
        }
        if(['rendering','paused','uploading'].includes(j.status)){
          card.append(Object.assign(document.createElement('progress'),{max:total,value:j.frames}));
          card.append(text('small',j.frames+' / '+total+(j.eta?' · ≈ '+Math.ceil(j.eta/60)+' daqiqa':'')));
        }
        for(const [command,label,allowed] of [['pause','Pauza',['rendering']],['resume','Davom etish',['paused','vram','error']],['stop','To‘xtatish',['rendering','paused','queued','vram','error']]]){
          if(allowed.includes(j.status)&&!done){
            const button=text('button',retry&&state.retryUpload&&command==='resume'?'MP4 ni qayta yuborish':label);
            button.onclick=()=>{if(command!=='stop'||confirm('Bu render to‘xtatilsinmi?'))call(command,{id:j.id});};
            card.append(button);
          }
        }
        list.append(card);
      }
      return true;
    }catch(e){
      if(e.message!=='400')web.update(null);
      controls.disabled=true;
      info.textContent=e.message==='403'?'Kod noto‘g‘ri':e.message==='400'?'Navbat holatini tekshiring':'Agent bilan aloqa yo‘q. Agent oynasi va mahalliy tarmoq ruxsatini tekshiring.';
    }finally{sending=false;connect.disabled=false;}
  }
  connect.onclick=()=>{code=input.value.trim();input.value='';call();};
  find('[data-test]').onclick=()=>call('benchmark',{mode:'gpu',color:color.value});
  find('[data-add]').onclick=()=>call('add',{mode:device.value,color:color.value,profile:device.value==='gpu'&&current?.turbo?profile.value:'ultra'});
  const timer=setInterval(()=>{if(loaded&&!document.hidden)call();},3500);
  const poll=setInterval(async()=>{if(!document.hidden){await refresh();films();}},60000);
  box.onclose=()=>{clearInterval(timer);clearInterval(poll);box.remove();};
  if(code)call();
}
