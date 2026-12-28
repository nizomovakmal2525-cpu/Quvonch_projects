const repo='nizomovakmal2525-cpu/Quvonch_projects';
const workflow='https://github.com/'+repo+'/actions/workflows/production.yml';
const download='https://raw.githubusercontent.com/'+repo+'/main/renderlab/Quvonch-Render.zip';
const labels={queued:'Navbatda',starting:'Tayyorlanmoqda',vram:'VRAM yetarli emas',rendering:'Render',paused:'Pauza',
  uploading:'Shifrlanmoqda va yuklanmoqda',uploaded:'Saqlanmoqda',processing:'GitHub Actions tekshirmoqda',sent:'Tayyor · Kutubxonani yangilang',stopped:'To‘xtatildi',error:'Xato · terminal va render.log ni tekshiring'};
const text=(tag,value)=>Object.assign(document.createElement(tag),{textContent:value});
const colors={amber:'Qahrabo',rose:'Anor',mint:'Yalpiz'};
const statusUrl='http://127.0.0.1:4899/queue';
let code='';
export function openLab(guest,catalog,refresh){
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
    }
  }
  films();
  document.body.append(box);
  box.showModal();
  if(guest){
    box.append(text('p','Domenus · Faqat ko‘rish'));
    box.onclose=()=>box.remove();
    return;
  }
  const form=document.createElement('div');
  form.innerHTML=`<details><summary>Windows agentini ulash</summary>
    <p><a href="${download}">Quvonch Render ZIP ↓</a> faylini to‘liq chiqaring. Python, Blender, FFmpeg va GitHub CLI kerak.</p>
    <p>Start.cmd ni oching. Terminaldagi kodni shu kompyuterda kiriting. Roblox Studio plagini va yo‘riqnoma ZIP ichida.</p></details>
    <div class="labRow"><input type="password" autocomplete="off" aria-label="Ulanish kodi" placeholder="Agent kodi"><button data-connect>Ulash</button></div>
    <output role="status">Agent ulanmagan</output><div data-stats></div>
    <fieldset disabled><div class="labRow">
    <select aria-label="Render qurilmasi"><option value="gpu">Local GPU</option><option value="auto">Avtomatik</option><option value="cloud">GitHub CPU</option></select>
    <select aria-label="Robot rangi" data-color><option value="amber">Qahrabo</option><option value="mint">Yalpiz</option><option value="rose">Anor</option></select></div>
    <button data-add>+ Render navbatiga qo‘shish</button></fieldset>
    <small>Shu ssenariyning rangli varianti · 0 Vibi krediti. Faqat kutubxonaga saqlanadi.</small>
    <div data-jobs></div><a href="${workflow}" target="_blank" rel="noopener">GitHub Actions holati ↗</a>`;
  box.append(form);
  const info=find('output'),connect=find('[data-connect]'),input=find('input'),controls=find('fieldset');
  let sending=false,loaded=false;
  async function call(action='status',args={}){
    if(sending||!code)return;
    sending=true;
    connect.disabled=true;
    try{
      const response=await fetch(statusUrl,{method:'POST',headers:{'Content-Type':'application/json','X-Studio-Code':code},
        body:JSON.stringify({action,...args}),signal:AbortSignal.timeout(6000),redirect:'error',credentials:'omit'});
      if(!response.ok)throw Error(String(response.status));
      const state=await response.json();
      loaded=true;
      controls.disabled=false;
      info.textContent='● Ulangan · '+(state.blender?'Blender tayyor':'Blender topilmadi');
      const gpu=state.gpu;
      find('[data-stats]').textContent=gpu?gpu.name+' · '+gpu.usage+'% · '+gpu.temp+' °C · '+gpu.free+' / '+gpu.total+' MiB bo‘sh':'NVIDIA topilmadi · Cloud rejimi mavjud';
      const list=find('[data-jobs]');
      list.replaceChildren();
      for(const j of [...state.items].reverse()){
        const card=document.createElement('article');
        const done=catalog().some(r=>r.id===j.id);
        card.append(text('strong',colors[j.color]+' · '+(done?'Tayyor':labels[j.status])));
        if(['rendering','paused','uploading'].includes(j.status)){
          card.append(Object.assign(document.createElement('progress'),{max:720,value:j.frames}));
          card.append(text('small',j.frames+' / 720'+(j.eta?' · ≈ '+Math.ceil(j.eta/60)+' daqiqa':'')));
        }
        for(const [command,label,allowed] of [['pause','Pauza',['rendering']],['resume','Davom etish',['paused','vram','error']],['stop','To‘xtatish',['rendering','paused','queued','vram','error']]]){
          if(allowed.includes(j.status)&&!done){
            const button=text('button',label);
            button.onclick=()=>{if(command!=='stop'||confirm('Bu render to‘xtatilsinmi?'))call(command,{id:j.id});};
            card.append(button);
          }
        }
        list.append(card);
      }
    }catch(e){
      controls.disabled=true;
      info.textContent=e.message==='403'?'Kod noto‘g‘ri':e.message==='400'?'Navbat holatini tekshiring':'Agent bilan aloqa yo‘q. Start.cmd va mahalliy tarmoq ruxsatini tekshiring.';
    }finally{sending=false;connect.disabled=false;}
  }
  connect.onclick=()=>{code=input.value.trim();input.value='';call();};
  find('[data-add]').onclick=()=>call('add',{mode:find('select').value,color:find('[data-color]').value});
  const timer=setInterval(()=>{if(loaded&&!document.hidden)call();},3500);
  const poll=setInterval(async()=>{if(loaded&&!document.hidden){await refresh();films();}},60000);
  box.onclose=()=>{clearInterval(timer);clearInterval(poll);box.remove();};
  if(code)call();
}
