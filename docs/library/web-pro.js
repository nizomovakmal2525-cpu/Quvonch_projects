const utf=new TextEncoder();
const status='https://raw.githubusercontent.com/nizomovakmal2525-cpu/Quvonch_projects/youtube-state/films-v2/web-status.bin';
const hash=async data=>new Uint8Array(await crypto.subtle.digest('SHA-256',data));
const el=(tag,text)=>Object.assign(document.createElement(tag),{textContent:text});
const ids=['28398876-f678-5353-97fc-5290100d3fc1','24e0d248-9c8f-5a7d-bd4e-b692672850a5','e3140372-9ef3-562e-b3f8-895869bd1399','abb6ed79-a654-5d7c-bbf9-e98198d10746','a98ff08f-2c3e-5cd2-bffe-f8d748652376'];
const labels={queued:'Navbatda',starting:'Tayyorlanmoqda',rendering:'Render',paused:'Pauza',processing:'Kutubxonaga yuborilmoqda',tested:'Sinov tayyor',sent:'Kutubxonada',stopped:'Bekor qilindi',error:'Xato'};
async function key(vault){
  const seed=vault.reader?Uint8Array.from(atob(vault.reader.calendar),c=>c.charCodeAt(0)):await hash(utf.encode('youtube-panel:'+vault.sync));
  return hash(new Uint8Array([...utf.encode('web-render-progress:'),...seed]));
}
export function proPanel(box,catalog,active,call){
  const vault=window.studio,guest=!!vault.reader,secret=key(vault);
  const panel=document.createElement('div');
  panel.className='webPro';
  panel.innerHTML='<section><small>4.9.9.9 · CLOUD &amp; LOCAL BRIDGE</small><h3>Blender · Cycles va EEVEE Pro</h3><p>RTX 3050 · 1080p · 24 fps</p></section><small data-bridge-report style="overflow-wrap:anywhere"></small><div data-pro-controls></div><strong>Render navbati</strong><small data-when>Holat tekshirilmoqda…</small><div data-pro-list></div>';
  const q=s=>panel.querySelector(s),when=q('[data-when]'),list=q('[data-pro-list]');
  let local=false,connecting=false;
  function report(state,gpu,stale=false){
    const node=q('[data-bridge-report]');
    if(!state?.session){node.textContent='';return;}
    const fresh=state.poll&&Date.now()/1000-state.poll<180&&!stale;
    node.textContent=[fresh?'Bridge · GitHub ulangan':state.poll?'Bridge · aloqa tasdiqlanmadi':'Bridge · GitHub tekshirilmoqda…',
      !guest?'Seans '+state.session:'',
      gpu?gpu.name+' · '+gpu.temp+' °C · '+gpu.usage+'% · '+gpu.free+' MiB bo‘sh':'',
      state.message].filter(Boolean).join(' · ');
  }
  function draw(rows){
    list.replaceChildren();
    for(const j of rows.slice().reverse()){
      const card=el('article','');
      card.append(el('strong',j.title+(j.web==='engines'?' · Cycles / EEVEE':j.web==='compare'?' · Web / Max':j.engine==='eevee'?' · EEVEE':' · Cycles')),el('small',labels[j.status]||j.status));
      if(j.total){
        const n=j.frames||0;
        const bar=Object.assign(document.createElement('progress'),{max:j.total,value:n});
        bar.setAttribute('aria-label',j.title);
        card.append(bar,el('small',n+' / '+j.total+(['engines','compare'].includes(j.web)?' · 2 × 30 sinov':' kadr')+(j.seconds?' · '+j.seconds+' s/kadr · ~'+j.eta+' min':'')));
      }
      if(j.result?.web){
        const r=j.result;
        card.append(el('small','Eski usul '+r.web+' s · Max '+r.max+' s · Bir xil '+r.same+'/30'+(r.normal?'':' · Harorat ta’sir qilgan')));
      }
      if(j.result?.eevee){
        const {cycles:c,eevee:e,mean,minimum,worst}=j.result;
        for(const [name,r] of [['Cycles',c],['EEVEE',e]]){
          card.append(el('small',name+' · '+r.seconds+' s · '+r.warm+' s/kadr (mediana) · '+r.peak+' °C · '+(r.gpu||'GPU tasdiqlanmadi')));
        }
        const valid=c.normal&&e.normal&&c.gpu&&e.gpu;
        card.append(el('strong',valid?(c.seconds===e.seconds?'Vaqt teng':(c.seconds>e.seconds?'EEVEE':'Cycles')+' '+(Math.max(c.seconds,e.seconds)/Math.min(c.seconds,e.seconds)).toFixed(2)+'× tezroq'):'GPU, pauza yoki harorat sababli sinovni qaytaring.'));
        card.append(el('small','SSIM · o‘rtacha '+mean+' · eng past '+minimum+' ('+worst+'-kadr). Yorug‘lik va akslarni Cycles-EEVEE.mp4 faylida tekshiring.'));
      }
      if(!guest&&['film','engines'].includes(j.web)&&['rendering','paused','error'].includes(j.status)){
        const id=el('small','Vazifa ID · '+j.id);id.style.overflowWrap='anywhere';card.append(id);
      }
      if(j.reason)card.append(el('small',j.reason));
      if(local&&!guest){
        const action={queued:'stop',rendering:'pause',paused:'resume',error:'resume'}[j.status];
        if(action){
          const b=el('button',action==='stop'?'Navbatdan olish':action==='pause'?'Pauza':j.status==='error'?'Qayta urinish':'Davom etish');
          b.onclick=()=>call(action,{id:j.id});card.append(b);
        }
      }
      list.append(card);
    }
    if(!rows.length)list.append(el('small','Hozircha vazifa yo‘q.'));
  }
  async function remote(){
    if(local||document.hidden)return;
    try{
      const r=await fetch(status+'?v='+Math.floor(Date.now()/60000),{cache:'no-store',signal:AbortSignal.timeout(9000)});
      if(!r.ok)throw Error();
      const raw=new Uint8Array(await r.arrayBuffer());
      const k=await crypto.subtle.importKey('raw',await secret,'AES-GCM',false,['decrypt']);
      const d=await crypto.subtle.decrypt({name:'AES-GCM',iv:raw.slice(0,12),additionalData:utf.encode('web-pro')},k,raw.slice(12));
      const data=JSON.parse(new TextDecoder().decode(d));
      if(local)return;
      when.textContent='Oxirgi hisobot · '+new Date(data.time*1000).toLocaleString('uz-UZ')+(Date.now()/1000-data.time>300?' · Eski ma’lumot':'');
      report(data.bridge,data.gpu,Date.now()/1000-data.time>240);draw(data.items);
    }catch{if(!local)report(null);if(!local)when.textContent='Masofaviy hisobot hali yo‘q yoki aloqa uzilgan.';}
  }
  box.querySelector('section').before(panel);
  const timer=setInterval(remote,60000);
  box.addEventListener('close',()=>clearInterval(timer),{once:true});
  remote();
  if(guest)return;
  const controls=q('[data-pro-controls]');
  controls.innerHTML='<button data-kit>Local Agent · Test bo‘limini ochish ↓</button><small>Bir marta yuklang. D diskli kompyuterda agentni oching va kodni kiriting. Telefon orqali holatni kuzatish mumkin.</small><div data-pair></div><div data-bridge hidden><label><input type="checkbox" data-telegram> Telegram · natija va xatolar</label><button data-toggle style="width:100%">Bridge’ni yoqish</button><small>GitHub egasi 5 film va 30 kadrli sinovni boshlashi, pauza qilishi yoki davom ettirishi mumkin. O‘chirish yangi so‘rovlarni to‘xtatadi. Navbatdagi ishlar saqlanadi.</small><a href="https://github.com/nizomovakmal2525-cpu/Quvonch_projects/actions/workflows/render-bridge.yml" target="_blank" rel="noopener">GitHub Actions · Bridge</a></div><fieldset disabled><button data-engines style="width:100%;background:#513bc0;color:white">Cycles va EEVEE · 30 kadrni solishtirish</button><small>Venera · 361–390 · har birida 30 kadr. Sinov filmni boshlamaydi.</small><label>Film uchun dvigatel<select data-engine style="width:100%"><option value="cycles">Cycles · OptiX</option><option value="eevee">EEVEE Pro</option></select></label><small>Har bir dvigatel o‘z papkasida davom etadi. Boshqasiga o‘tsangiz, uning kadrlari alohida yaratiladi.</small><div class="labRow"><button data-check>Web va Max · 30 kadr</button><button data-all>5 ta filmni qo‘shish</button></div><small>Venera · Quyosh tutilishi · Egizaklar · Okean · Kosmik stansiya</small><label>Videoni tanlang<select aria-label="3D uchun video" data-pick style="width:100%"></select></label><small data-note></small><button data-run style="background:#513bc0;color:white;width:100%">3D navbatiga qo‘shish</button></fieldset><small role="status" data-hint-pro></small>';
  const pick=q('[data-pick]'),note=q('[data-note]'),hint=q('[data-hint-pro]'),kit=q('[data-kit]');
  const rows=catalog();
  for(const [i,v] of rows.entries())pick.add(new Option(v.title,i,false,v.src===active));
  const episode=()=>ids.indexOf(rows[pick.value]?.src?.split('/').pop().replace('.mp4',''))+1;
  pick.onchange=()=>{note.textContent=episode()?'Maxsus 3D sahnalar · 5 daqiqa · mavjud kadrlar saqlanadi.':'3D Cinema · asl video harakatlanuvchi Blender sahnasidagi ekranda ko‘rsatiladi. Ovoz saqlanadi.';};
  pick.onchange();
  async function send(action,extra={},src){
    if(connecting)return;
    connecting=true;
    hint.textContent=src?'Asl video agentga uzatilmoqda…':'Agentga yuborilmoqda…';
    try{
      const monitor=btoa(String.fromCharCode(...await secret));
      const data=src?await vault.read(src):null;
      if(data?.byteLength>=200*1024*1024)throw Error('Fayl 200 MB dan katta.');
      const ok=await call(action,{...extra,engine:q('[data-engine]').value,monitor},data);
      hint.textContent=ok?(action==='bridge'?'Bridge sozlamasi saqlandi.':'Navbat yangilandi.'):'Agent holatini tekshiring va qayta urining.';
    }catch(e){hint.textContent=e.message||'Video ochilmadi.';}
    finally{connecting=false;}
  }
  q('[data-engines]').onclick=()=>send('engines');
  q('[data-check]').onclick=()=>send('compare');
  q('[data-all]').onclick=()=>send('film',{episodes:[1,2,3,4,5]});
  q('[data-run]').onclick=()=>{
    const v=rows[pick.value];
    if(v)episode()?send('film',{episodes:[episode()]}):send('stage',{title:v.title.slice(0,100)},v.src);
  };
  kit.onclick=async()=>{
    const {openTests}=await import('./test-downloads.js?v=4');
    openTests(vault);
  };
  const toggle=q('[data-toggle]'),notify=q('[data-telegram]');
  let enabled=false;
  toggle.onclick=()=>send('bridge',{enabled:!enabled,telegram:notify.checked});
  return {pair:q('[data-pair]'),update(state){
    local=Array.isArray(state?.web);
    q('[data-bridge]').hidden=!local||!state.bridge;
    enabled=!!state?.bridge?.session;
    notify.disabled=enabled;
    if(enabled)notify.checked=state.bridge.telegram;
    toggle.textContent=enabled?'Bridge’ni o‘chirish':'Bridge’ni yoqish';
    if(local)report(state.bridge,null);
    else report(null);
    if(local&&!state.bridge)hint.textContent='Bridge uchun Test bo‘limidan 4.9.9.9 agentini oling.';
    q('fieldset').disabled=!local||!state?.blender||!state?.gpu?.name?.includes('RTX 3050');
    q('[data-engines]').disabled=q('[data-engine]').disabled=!state?.eeveePro;
    if(!state?.eeveePro)q('[data-engine]').value='cycles';
    if(local){
      when.textContent='Mahalliy · '+new Date().toLocaleTimeString('uz-UZ');
      draw(state.web);
      if(!state.eeveePro)hint.textContent='EEVEE uchun yangi Windows agentini yuklang.';
      if(q('fieldset').disabled)hint.textContent='Blender va RTX 3050 ulanishini tekshiring.';
    }else if(state)when.textContent='Web Pro uchun yangi agentni yuklang.';
    else {list.replaceChildren();remote();}
  }};
}
