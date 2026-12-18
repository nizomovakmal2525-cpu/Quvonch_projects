(()=>{
  const root=new URL('.',document.currentScript.src);
  const isLibrary=location.pathname.startsWith(root.pathname+'library/');
  const slot='studio.session.'+root.pathname;
  const utf=new TextEncoder();
  const decode=bytes=>new TextDecoder().decode(bytes);
  const b64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  const cryptoAPI=crypto.subtle;
  const get=async (name,cache='no-store')=>{
    const res=await fetch(new URL(name,root),{cache});
    if(!res.ok)throw Error('network');
    return res;
  };
  const hash=async name=>Array.from(new Uint8Array(await cryptoAPI.digest('SHA-256',utf.encode(name))),
    b=>b.toString(16).padStart(2,'0')).join('');
  async function start(credential){
    const accounts=await (await get('account.json')).json();
    const saved=sessionStorage.getItem(slot);
    const secret=credential && await cryptoAPI.importKey('raw',utf.encode(credential),'PBKDF2',false,['deriveBits']);
    let account,raw;
    for(const data of [accounts,accounts.viewer].filter(Boolean)){
      raw=saved;
      if(secret){
        const bits=await cryptoAPI.deriveBits({name:'PBKDF2',salt:b64(data.salt),iterations:data.rounds,hash:'SHA-256'},secret,256);
        raw=btoa(String.fromCharCode(...new Uint8Array(bits)));
      }
      const key=await cryptoAPI.importKey('raw',b64(raw),'AES-GCM',false,['decrypt']);
      try{
        account=JSON.parse(decode(await cryptoAPI.decrypt({name:'AES-GCM',iv:b64(data.iv),additionalData:utf.encode('studio-v1')},key,b64(data.wrapped))));
        break;
      }catch(error){
        if(error.name!=='OperationError')throw error;
      }
    }
    if(!account)throw new DOMException('Invalid credentials','OperationError');
    const folder=account.reader?'vault/view/':'vault/';
    const pk=await cryptoAPI.importKey('pkcs8',b64(account.pk),{name:'RSA-OAEP',hash:'SHA-256'},false,['unwrapKey']);
    let index=await (await get(folder+'index.json')).json();
    async function read(name){
      const id=await hash(name);
      if(!index[id])throw Error('missing');
      const buf=await (await get(folder+id+'.bin?v='+index[id],'default')).arrayBuffer();
      const aes=await cryptoAPI.unwrapKey('raw',buf.slice(0,384),pk,'RSA-OAEP','AES-GCM',false,['decrypt']);
      const data=await cryptoAPI.decrypt({name:'AES-GCM',iv:buf.slice(384,396),additionalData:utf.encode(name)},aes,buf.slice(396));
      if(name.endsWith('.zip') && decode(data.slice(0,5))==='QZIP1'){
        const pieces=JSON.parse(decode(data.slice(5)));
        const files=await Promise.all(pieces.map((part,i)=>i%2?read(part):b64(part)));
        return new Blob(files,{type:'application/zip'});
      }
      return data;
    }
    const cache=new Map();
    async function catalog(){
      index=await (await get(folder+'index.json')).json();
      const batches=await Promise.all(index.groups.map(async name=>{
        const tag=index[await hash(name)];
        if(!cache.has(tag))cache.set(tag,JSON.parse(decode(await read(name))));
        return cache.get(tag);
      }));
      return JSON.stringify(batches.flat());
    }
    const html=decode(await read(isLibrary?'library/index.html':'index.html'));
    sessionStorage.setItem(slot,raw);
    document.open();
    window.studio={catalog,read,sync:account.sync,reader:account.reader};
    document.write(html);
    document.close();
    const logout=()=>{
      sessionStorage.removeItem(slot);
      document.documentElement.style.visibility='hidden';
      location.replace(new URL(isLibrary?'library/':'./',root));
    };
    const channel=typeof BroadcastChannel==='function'?new BroadcastChannel(slot):null;
    if(channel)channel.onmessage=logout;
    window.addEventListener('pageshow',e=>{if(e.persisted)location.reload();});
    document.addEventListener('click',e=>{
      if(e.target.closest('#exit,#leave')){
        channel?.postMessage('logout');
        logout();
      }
    });
  }
  const form=document.querySelector('#login'),btn=document.querySelector('#enter'),msg=document.querySelector('#msg');
  async function attempt(credential){
    btn.disabled=true;
    btn.textContent='Ochilmoqda…';
    msg.textContent='';
    try{await start(credential);}
    catch(e){
      sessionStorage.removeItem(slot);
      msg.textContent=e.name==='OperationError'?'Login yoki parol noto‘g‘ri.':'Sayt ochilmadi. Internetni tekshirib qayta urinib ko‘ring.';
      btn.disabled=false;
      btn.textContent='Kirish →';
    }
  }
  form.onsubmit=e=>{
    e.preventDefault();
    const password=document.querySelector('#password');
    attempt(document.querySelector('#user').value.trim()+'\0'+password.value);
    password.value='';
  };
  if(sessionStorage.getItem(slot))attempt();
})();
