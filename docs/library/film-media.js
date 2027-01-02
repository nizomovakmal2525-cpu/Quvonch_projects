const enc=new TextEncoder();
const root='https://raw.githubusercontent.com/nizomovakmal2525-cpu/Quvonch_projects/youtube-state/films-v2/';
const table=Uint32Array.from({length:256},(_,x)=>{
  for(let i=0;i<8;i++)x=x&1?0xedb88320^(x>>>1):x>>>1;
  return x;
});
// ZIP STORE avoids recompressing H.264. At most seven films per archive.
export async function zip(rows,read){
  const files=[],index=[];
  let offset=0;
  function add(name,data){
    let crc=-1;
    for(const b of data)crc=table[(crc^b)&255]^(crc>>>8);
    const filename=enc.encode(name);
    const local=new Uint8Array(30+filename.length),l=new DataView(local.buffer);
    l.setUint32(0,0x04034b50,true);l.setUint16(4,20,true);l.setUint16(12,33,true);
    l.setUint32(14,~crc,true);
    for(const i of [18,22])l.setUint32(i,data.length,true);
    l.setUint16(26,filename.length,true);local.set(filename,30);
    const entry=new Uint8Array(46+filename.length),d=new DataView(entry.buffer);
    d.setUint32(0,0x02014b50,true);d.setUint16(4,20,true);
    entry.set(local.subarray(4,30),6);d.setUint32(42,offset,true);entry.set(filename,46);
    index.push(entry);files.push(local,data);
    offset+=local.length+data.length;
  }
  for(const [i,v] of rows.entries()){
    const id=String(i+1).padStart(2,'0');
    add(id+'.mp4',new Uint8Array(await read(v.src)));
    add(id+'.txt',enc.encode([v.title,v.uz,v.description,v.tags,v.script].join('\n\n')));
  }
  const end=new Uint8Array(22),d=new DataView(end.buffer);
  d.setUint32(0,0x06054b50,true);
  for(const i of [8,10])d.setUint16(i,index.length,true);
  d.setUint32(12,index.reduce((n,x)=>n+x.length,0),true);d.setUint32(16,offset,true);
  return new Blob([...files,...index,end],{type:'application/zip'});
}

export async function media(vault){
  const guest=vault.reader,archives=new Map(),original=vault.read;
  const seed=guest?Uint8Array.from(atob(guest.calendar),c=>c.charCodeAt(0)):enc.encode(vault.sync);
  const hash=await crypto.subtle.digest('SHA-256',new Uint8Array([...enc.encode('film-v1:'),...seed]));
  const key=await crypto.subtle.importKey('raw',hash,'AES-GCM',false,['decrypt']);
  async function read(name){
    if(!name.startsWith('films/'))return original(name);
    if(!guest&&archives.has(name))return zip(archives.get(name),read);
    const current=state.rows.find(r=>r.src===name||r.poster===name);
    const file=current?.media?current.media+name.slice(-4):name.slice(6);
    if((guest||!['Saturn-Ultra-RTX-D.zip','Saturn-Control.exe','Web-Render-Studio-Pro.exe','Web-Render-EEVEE-Pro.exe'].includes(file))&&!/^((index|rivals)\.bin|[a-f0-9-]{36}\.(mp4|jpg))$/.test(file))throw Error('path');
    const path=(guest?'view/':'')+file;
    const r=await fetch(root+path+(file.endsWith('.bin')?'?v='+Math.floor(Date.now()/30000):'?v='+String(state.rows.find(r=>r.src===name||r.poster===name)?.bytes||0)),
      {cache:'no-store',signal:AbortSignal.timeout(file.endsWith('.bin')?7000:120000)});
    if(!r.ok)throw Error('media');
    const raw=Uint8Array.fromBase64?Uint8Array.fromBase64(await r.text()).buffer:Uint8Array.from(atob(await r.text()),c=>c.charCodeAt(0)).buffer;
    const data=await crypto.subtle.decrypt({name:'AES-GCM',iv:raw.slice(0,12),additionalData:enc.encode(path)},key,raw.slice(12));
    if(file==='Saturn-Control.exe'){
      const digest=await crypto.subtle.digest('SHA-256',data);
      const hex=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
      if(hex!=='1c871bda523f05726b5a7d503329f739392ba38b6181f68ede8e7e5c1f28bdd7')throw Error('Launcher integrity');
    }
    return data;
  }
  vault.read=read;
  let state={rows:[],jobs:{}},loading;
  async function load(){
    try{
      const stream=new Blob([await read('films/index.bin')]).stream().pipeThrough(new DecompressionStream('gzip'));
      const next=await new Response(stream).json();
      const groups=new Map();
      if(!guest)for(const row of [...next.rows].reverse()){
        const n=groups.get(row.group)||0;
        groups.set(row.group,n+1);
        row.archive='films/Quvonch-'+row.group.slice(0,8)+'-'+(1+Math.floor(n/7))+'.zip';
        if(n%7===0)archives.set(row.archive,[]);
        archives.get(row.archive).push(row);
      }
      state=next;
    }catch{state.offline=true;}
    return state;
  }
  return ()=>loading??=load().finally(()=>loading=null);
}
