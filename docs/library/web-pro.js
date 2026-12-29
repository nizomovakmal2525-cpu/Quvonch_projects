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
  panel.innerHTML='<section><small>WEB RENDER STUDIO PRO</small><h3>Blender · Ultra RTX Max</h3><p>RTX 3050 · 1080p · 24 fps</p></section><div data-pro-controls></div><strong>Render navbati</strong><small data-when>Holat tekshirilmoqda…</small><div data-pro-list></div>';
  const q=s=>panel.querySelector(s),when=q('[data-when]'),list=q('[data-pro-list]');
  let local=false,connecting=false;
  function draw(rows){
    list.replaceChildren();
    for(const j of rows.slice().reverse()){
      const card=el('article','');
      card.append(el('strong',j.title),el('small',labels[j.status]||j.status));
      if(j.total){
        const n=j.frames||0;
        const bar=Object.assign(document.createElement('progress'),{max:j.total,value:n});
        bar.setAttribute('aria-label',j.title);
        card.append(bar,el('small',n+' / '+j.total+(j.web==='compare'?' · 2 × 30 sinov':' kadr')+(j.seconds?' · '+j.seconds+' s/kadr · ~'+j.eta+' min':'')));
      }
      if(j.result?.web){
        const r=j.result;
        card.append(el('small','Eski usul '+r.web+' s · Max '+r.max+' s · Bir xil '+r.same+'/30'+(r.normal?'':' · Harorat ta’sir qilgan')));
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
      draw(data.items);
    }catch{if(!local)when.textContent='Masofaviy hisobot hali yo‘q yoki aloqa uzilgan.';}
  }
  box.querySelector('section').before(panel);
  const timer=setInterval(remote,60000);
  box.addEventListener('close',()=>clearInterval(timer),{once:true});
  remote();
  if(guest)return;
  const controls=q('[data-pro-controls]');
  controls.innerHTML='<button data-kit>Windows agentini yuklab olish ↓</button><small>Bir marta yuklang. D diskli kompyuterda agentni oching va kodni kiriting. Telefon orqali holatni kuzatish mumkin.</small><div data-pair></div><fieldset disabled><div class="labRow"><button data-check>30 kadrni solishtirish</button><button data-all>5 ta filmni qo‘shish</button></div><small>Venera · Quyosh tutilishi · Egizaklar · Okean · Kosmik stansiya</small><label>Videoni tanlang<select aria-label="3D uchun video" data-pick style="width:100%"></select></label><small data-note></small><button data-run style="background:#513bc0;color:white;width:100%">3D navbatiga qo‘shish</button></fieldset><small role="status" data-hint-pro></small>';
  const pick=q('select'),note=q('[data-note]'),hint=q('[data-hint-pro]'),kit=q('[data-kit]');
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
      const ok=await call(action,{...extra,monitor},data);
      hint.textContent=ok?'Navbat yangilandi.':'Agent holatini tekshiring va qayta urining.';
    }catch(e){hint.textContent=e.message||'Video ochilmadi.';}
    finally{connecting=false;}
  }
  q('[data-check]').onclick=()=>send('compare');
  q('[data-all]').onclick=()=>send('film',{episodes:[1,2,3,4,5]});
  q('[data-run]').onclick=()=>{
    const v=rows[pick.value];
    if(v)episode()?send('film',{episodes:[episode()]}):send('stage',{title:v.title.slice(0,100)},v.src);
  };
  kit.onclick=async()=>{
    kit.disabled=true;hint.textContent='Agent yuklanmoqda…';
    try{
      const name='Web-Render-Studio-Pro.exe',data=await vault.read('films/'+name);
      const digest=Array.from(await hash(data),b=>b.toString(16).padStart(2,'0')).join('');
      if(digest!=='fafd4f180920840bafa2bf62c902c09bac24947e3e69cb29dc31d08d9c2a8442')throw Error();
      const a=Object.assign(document.createElement('a'),{href:URL.createObjectURL(new Blob([data])),download:name});
      a.click();setTimeout(()=>URL.revokeObjectURL(a.href),60000);hint.textContent='Agentni oching va terminaldagi kodni kiriting.';
    }catch{hint.textContent='Agentni yuklab bo‘lmadi. Internetni tekshiring.';}
    finally{kit.disabled=false;}
  };
  return {pair:q('[data-pair]'),update(state){
    local=Array.isArray(state?.web);
    q('fieldset').disabled=!local||!state?.blender||!state?.gpu?.name?.includes('RTX 3050');
    if(local){
      when.textContent='Mahalliy · '+new Date().toLocaleTimeString('uz-UZ');
      draw(state.web);
      if(q('fieldset').disabled)hint.textContent='Blender va RTX 3050 ulanishini tekshiring.';
    }else if(state)when.textContent='Web Pro uchun yangi agentni yuklang.';
    else {list.replaceChildren();remote();}
  }};
}
