// Newest first. Each file is stored encrypted in films-v2 under a unique name.
export const installers=[
  {name:'Quvonch-Local-Bridge.exe',title:'Local Agent · Cloud & Local Bridge',version:'4.9.9.9',size:59648000,
   note:'Bir marta yuklab oling. Agentni oching, Render Studio’da ulaning va Bridge’ni yoqing. Har yangi seansda masofaviy boshqaruv o‘chiq boshlanadi.',
   sha:'ee6f256017b1ada4b764464d1f98a77f5e781bf4b6dbbc920ab287eea37b20b8'},
  {name:'Web-Render-EEVEE-Pro.exe',title:'Blender EEVEE Pro',version:'4.9.9.8',size:59645440,
   note:'Venera sahnasining 30 kadrini Cycles va EEVEE’da solishtiring. Render Studio orqali boshqariladi.',
   sha:'4fe7ce5c97e44308c2bc9ea60409165a546ed76969e51c4ed911f8977ada94eb'},
  {name:'Web-Render-Studio-Pro.exe',title:'Web Render Studio Pro',version:'4.9.9.7',size:59642880,
   note:'Avvalgi agent. Cycles’da Web va Max usullarini solishtiradi.',
   sha:'fafd4f180920840bafa2bf62c902c09bac24947e3e69cb29dc31d08d9c2a8442'},
  {name:'Saturn-Control.exe',title:'Saturn 3D',version:'Balanced / Ultra RTX',size:15234048,
   note:'Faqat Saturn filmi uchun. Dastur ochilgach, 10 soniyada rejim tanlamasangiz, Balanced avtomatik boshlanadi.',
   sha:'1c871bda523f05726b5a7d503329f739392ba38b6181f68ede8e7e5c1f28bdd7'}
];

const base='https://raw.githubusercontent.com/nizomovakmal2525-cpu/Quvonch_projects/youtube-state/films-v2/';
const encode=text=>new TextEncoder().encode(text);
function decode(text){
  return Uint8Array.fromBase64?Uint8Array.fromBase64(text):Uint8Array.from(atob(text),c=>c.charCodeAt(0));
}

// Each range ends on a base64 quartet. Retry only the missing range.
export async function fetchInstaller(vault,item,progress,signal){
  if(vault.reader||!installers.includes(item)||!vault.sync)throw Error('Hisobga qayta kiring.');
  const length=4*Math.ceil((item.size+28)/3),step=4*1024*1024;
  const raw=new Uint8Array(item.size+28);
  let next=0,done=0;
  async function worker(){
    while(next<length){
      const start=next;
      next+=step;
      const end=Math.min(start+step,length);
      for(let attempt=0;attempt<3;attempt++){
        signal.throwIfAborted();
        try{
          const res=await fetch(base+item.name+'?part='+start+'&rev='+item.sha.slice(0,8)+'&try='+attempt,{
            headers:{Range:'bytes='+start+'-'+(end-1)},signal:AbortSignal.any([signal,AbortSignal.timeout(45000)])});
          if(res.status!==206){
            await res.body?.cancel();
            if(res.status===200)throw Error('range');
            throw Error('HTTP '+res.status);
          }
          const text=await res.text();
          if(text.length!==end-start)throw Error('incomplete');
          raw.set(decode(text),start/4*3);
          done+=text.length;
          progress(Math.floor(done*100/length)+'% · '+(done*.75/1e6).toFixed(1)+' MB');
          break;
        }catch(err){
          if(signal.aborted||err.message==='range'||attempt===2)throw err;
          progress('Qism qayta yuklanmoqda…');
        }
      }
    }
  }
  try{
    await workerPool();
  }catch{
    signal.throwIfAborted();
    progress('Muqobil usulda yuklanmoqda…');
    try{
      const res=await fetch(base+item.name+'?v=0',{signal:AbortSignal.any([signal,AbortSignal.timeout(300000)])});
      if(!res.ok)throw Error();
      const text=await res.text();
      if(text.length!==length)throw Error();
      raw.set(decode(text));
    }catch{throw Error('GitHub’dan fayl kelmadi. Ulanishni tekshirib, qayta urining.');}
  }
  async function workerPool(){
    const result=await Promise.allSettled([worker(),worker(),worker()]);
    if(result.some(x=>x.status==='rejected'))throw Error('range');
  }
  progress('Fayl tekshirilmoqda…');
  try{
    const hash=await crypto.subtle.digest('SHA-256',encode('film-v1:'+vault.sync));
    const key=await crypto.subtle.importKey('raw',hash,'AES-GCM',false,['decrypt']);
    const data=await crypto.subtle.decrypt({name:'AES-GCM',iv:raw.subarray(0,12),additionalData:encode(item.name)},key,raw.subarray(12));
    const digest=await crypto.subtle.digest('SHA-256',data);
    if(data.byteLength!==item.size||Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,'0')).join('')!==item.sha)throw Error();
    return data;
  }catch{throw Error('Fayl tasdiqlanmadi. Sahifani yangilab qayta urining.');}
}

export function openTests(vault){
  const controller=new AbortController();
  const urls=[];
  const box=document.createElement('dialog');
  box.id='testDownloads';
  box.setAttribute('aria-labelledby','testTitle');
  box.innerHTML='<form method="dialog"><button aria-label="Yopish">×</button></form><h2 id="testTitle">Test</h2>';
  const add=(tag,text,parent=box)=>{
    const node=document.createElement(tag);
    node.textContent=text;
    parent.append(node);
    return node;
  };
  const guide=add('article','');
  add('small','HUJJAT · 4.9.9.8',guide);
  add('h3','Quvonch Studio · Codex Local',guide);
  add('p','Local chatga shu faylni biriktiring. Unda loyiha holati va Veneraning 30 kadrini Blender’da solishtirish tartibi bor.',guide);
  const filename='Quvonch-Studio-Local.md';
  add('small',filename+' · 16,7 KB',guide);
  if(!vault.reader){
    const save=add('button','↓ Hujjatni yuklab olish (.md)',guide);
    const notice=add('small','',guide);
    notice.setAttribute('role','status');
    save.onclick=async()=>{
      save.disabled=true;
      notice.textContent='Hujjat tekshirilmoqda…';
      try{
        const data=await vault.read(filename);
        const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',data));
        if(Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join('')!=='5ce0e0ec37a6fc307d691e42d81bc8b1d87b652dab16865c1169f4d6d2bac488')throw Error();
        if(!box.open)return;
        const url=URL.createObjectURL(new Blob([data],{type:'text/markdown;charset=utf-8'}));
        urls.push(url);
        const link=add('a','Faylni saqlash',guide);
        link.href=url;
        link.download=filename;
        link.style.cssText='display:inline-block;padding:12px 0;font-weight:800;color:#513bc0';
        save.remove();
        notice.textContent='Yuklash boshlanmasa, havolani bosing.';
        link.click();
      }catch{
        notice.textContent='Hujjat ochilmadi. Sahifani yangilab qayta urining.';
        save.disabled=false;
      }
    };
  }else add('small','Domenus · Faqat ko‘rish',guide);
  add('h3','Windows dasturlari');
  add('p','Windows · 64 bit · D disk');
  if(!vault.reader)add('p','Yangi agentni ochishdan oldin eski agentni yoping. Ulanish kodini faqat Render Studio’da kiriting.');
  for(const [i,item] of installers.entries()){
    const card=add('article','');
    add('small',(i===0?'Eng yangi · ':'')+item.version,card);
    add('h3',item.title,card);
    add('p',item.note,card);
    add('small',item.name+' · '+(item.size/1e6).toFixed(1)+' MB',card);
    if(vault.reader)continue;
    const button=add('button','↓ Yuklab olish',card);
    button.setAttribute('aria-label',item.title+' yuklab olish');
    const status=add('small','',card);
    status.setAttribute('role','status');
    button.onclick=async()=>{
      button.disabled=true;
      status.textContent='Yuklanmoqda…';
      try{
        const data=await fetchInstaller(vault,item,t=>status.textContent=t,controller.signal);
        if(!box.open)return;
        const url=URL.createObjectURL(new Blob([data],{type:'application/octet-stream'}));
        urls.push(url);
        const link=add('a','↓ Faylni saqlash',card);
        link.href=url;
        link.download=item.name;
        link.style.cssText='display:inline-block;padding:12px 0;font-weight:800;color:#513bc0';
        button.remove();
        status.textContent='Fayl tekshirildi. Yuklash boshlanmasa, quyidagi havolani bosing. Yuklamalarni Ctrl + J orqali ko‘ring.';
        link.click();
      }catch(err){
        status.textContent=err.message;
      }finally{button.disabled=false;}
    };
  }
  box.onclose=()=>{
    controller.abort();
    box.remove();
    setTimeout(()=>urls.forEach(url=>URL.revokeObjectURL(url)),60000);
  };
  document.body.append(box);
  box.showModal();
}
