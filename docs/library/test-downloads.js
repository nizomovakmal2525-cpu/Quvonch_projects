// Newest first. Each file is stored encrypted in films-v2 under a unique name.
export const installers=[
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

export function openTests(vault,ready){
  const box=document.createElement('dialog');
  box.id='testDownloads';
  box.setAttribute('aria-labelledby','testTitle');
  box.innerHTML='<form method="dialog"><button aria-label="Yopish">×</button></form><h2 id="testTitle">Test</h2><p>Windows · 64 bit · D disk</p>';
  const add=(tag,text,parent=box)=>{
    const node=document.createElement(tag);
    node.textContent=text;
    parent.append(node);
    return node;
  };
  add('p',vault.reader?'Domenus · Faqat ko‘rish':'Yangi agentni ochishdan oldin eski agentni yoping. Ulanish kodini faqat Render Studio’da kiriting.');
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
        if(!await ready)throw Error('media');
        const data=await vault.read('films/'+item.name);
        if(!box.open)return;
        const url=URL.createObjectURL(new Blob([data],{type:'application/octet-stream'}));
        const link=Object.assign(document.createElement('a'),{href:url,download:item.name});
        link.click();
        setTimeout(()=>URL.revokeObjectURL(url),60000);
        status.textContent='Fayl tekshirildi. Brauzer yuklamalarini ko‘ring.';
      }catch{
        status.textContent='Faylni olish yoki tekshirish imkoni bo‘lmadi. Qayta urining.';
      }finally{button.disabled=false;}
    };
  }
  box.onclose=()=>box.remove();
  document.body.append(box);
  box.showModal();
}
