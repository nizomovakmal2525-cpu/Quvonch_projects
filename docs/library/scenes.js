const node=(tag,text='',className='')=>Object.assign(document.createElement(tag),{textContent:text,className});
const button=(label,onclick)=>Object.assign(node('button',label),{type:'button',onclick});
const once=(target,type)=>new Promise((resolve,reject)=>{
  const ctl=new AbortController(),options={signal:ctl.signal};
  target.addEventListener(type,()=>{ctl.abort();resolve();},options);
  target.addEventListener('error',()=>{ctl.abort();reject(Error('media'));},options);
});

export function show(v,url,vault,panel,guest,refresh){
  const q=v.quality, editor=v.editor||{}, draft=editor.candidate;
  const dialog=node('dialog','','sceneStudio'), header=node('header'),strip=node('div','','sceneStrip');
  const title=node('h2','Sahna muharriri'), stage=node('div','','sceneStage');
  const info=node('p'),note=node('p',editor.message||''),actions=node('div','','sceneActions');
  const stamp=f=>(f/q.fps).toFixed(2)+' s';
  let selected=draft?.index??0,asset,busy=false,submitted=false;
  const variant=node('section','','sceneActions');
  const player=src=>Object.assign(node('video'),{src,playsInline:true,muted:true,preload:'auto'});
  const before=player(url),thumb=player(url),after=player(''),players=[before];
  const close=()=>dialog.close();
  header.append(title,button('Yopish ×',close));
  const compare=button('▶ Sahna',async()=>{
    if(!before.paused){players.forEach(p=>p.pause());return;}
    const shot=q.shots[selected];
    players.forEach(p=>p.currentTime=shot.start/q.fps);
    before.muted=false;
    try{await Promise.all(players.map(p=>p.play()));}
    catch{note.textContent='Ijro uchun yana bosing.';}
  });
  before.onplay=()=>{
    compare.textContent='Ⅱ Pauza';
    const step=()=>{
      if(before.paused)return;
      if(before.currentTime>=q.shots[selected].end/q.fps)players.forEach(p=>p.pause());
      else requestAnimationFrame(step);
    };
    step();
  };
  before.onpause=()=>compare.textContent='▶ Sahna';
  function view(label,p){
    const figure=node('figure');
    figure.append(p,node('figcaption',label));
    stage.append(figure);
    return figure;
  }
  view('Joriy',before);
  const next=view('Yangi variant',after);
  next.hidden=true;
  function select(i){
    selected=i;
    const shot=q.shots[i];
    Array.from(strip.children).forEach((b,k)=>b.setAttribute('aria-pressed',String(i===k)));
    players.forEach(p=>{p.pause();p.currentTime=shot.start/q.fps;});
    next.hidden=i!==draft?.index||!asset;
    variant.hidden=i!==draft?.index;
    info.textContent=(i+1)+'-sahna · '+stamp(shot.start)+' – '+stamp(shot.end)+' · '+shot.alerts+' ta ogohlantirish';
  }
  const tiles=q.shots.map((shot,i)=>{
    const canvas=node('canvas'),b=button('',()=>select(i));
    canvas.width=144;canvas.height=92;
    b.append(canvas,node('span',(shot.alerts?'⚠ ':'')+(i+1)+' · '+stamp(shot.start)));
    strip.append(b);
    return canvas;
  });
  async function images(){
    if(!thumb.readyState)await once(thumb,'loadeddata');
    for(const [i,shot] of q.shots.entries()){
      if(!dialog.open)return;
      const wait=once(thumb,'seeked');
      thumb.currentTime=(shot.start+shot.end)/2/q.fps;
      await wait;
      const w=144,h=92,r=Math.min(w/thumb.videoWidth,h/thumb.videoHeight);
      const x=thumb.videoWidth*r,y=thumb.videoHeight*r;
      tiles[i].getContext('2d').drawImage(thumb,(w-x)/2,(h-y)/2,x,y);
    }
  }
  async function send(action,data){
    if(guest||busy||submitted)return;
    busy=true;
    note.textContent='Navbat tekshirilmoqda…';
    try{
      const ok=await panel.scene(v,action,data);
      submitted=true;
      actions.querySelectorAll('button').forEach(b=>b.disabled=true);
      note.textContent=ok?'Yuborildi. GitHub Actions natijasini kuting, so‘ng yangilang.':'Qurilmada saqlandi. Aloqa tiklangach yuboriladi.';
    }catch{note.textContent='Navbat band yoki o‘zgargan. Kutubxonani yangilang.';}
    finally{busy=false;}
  }
  const bar=node('div','','sceneBar');
  bar.append(compare,button('Yangilash',()=>{close();refresh(true);}));
  dialog.append(header,strip,stage,bar,info,note,actions);
  note.setAttribute('role','status');
  if(guest)actions.append(node('p','Domenus · Faqat ko‘rish'));
  else{
    if(draft){
      const apply=button((draft.index+1)+'-sahnani tasdiqlash',()=>{
        if(confirm('Yangi variant joriy videoga qo‘llansinmi? Avvalgi versiya saqlanadi.'))
          send('scene-apply',{target:draft.media,confirm:true});
      });
      apply.disabled=true;
      actions.append(variant);
      variant.append(node('strong','Gemini · '+(draft.index+1)+'-sahna · '+draft.attempts+' urinish'),
        node('p',draft.analysis),node('p',(draft.review?'Diqqat, qo‘lda tekshiring · ':'')+
        'Yangi sahnada '+draft.quality.shots[draft.index].alerts+' ta ogohlantirish'),apply);
      if(draft.quality.held&&v.eligible)variant.append(node('p','Avtomatik navbat uchun sifat tekshiruvidan o‘tmadi.'));
      vault.read('films/'+draft.media+'.mp4').then(data=>{
        if(!dialog.open)return;
        after.src=asset=URL.createObjectURL(new Blob([data],{type:'video/mp4'}));
        players.push(after);
        after.onloadeddata=()=>{
          select(selected);
          apply.disabled=submitted||!!(draft.quality.held&&v.eligible);
        };
      }).catch(()=>note.textContent='Yangi variantni ochib bo‘lmadi.');
    }
    const input=node('textarea');
    input.maxLength=600;
    input.placeholder='Masalan, kamerani daryo tomon sekin yaqinlashtir…';
    input.setAttribute('aria-label','Gemini uchun ko‘rsatma');
    const create=button('Tanlangan sahnani qayta yaratish',()=>{
      if(!draft||confirm('Tasdiqlanmagan variant o‘rniga boshqa variant yaratilsinmi?'))
        send('scene-draft',{index:selected,prompt:input.value.trim()});
    });
    actions.append(input,create,node('small','Uslub, personaj, Bella ovozi va subtitr vaqti saqlanadi. Vibi · 0 kredit.'));
    if(editor.history){
      actions.append(node('strong','Versiyalar tarixi'));
      editor.history.forEach((item,i)=>{
        const current=item.media===v.media;
        const restore=button((i?'V'+(i+1):'Asl nusxa')+' · '+new Date(item.created).toLocaleString('uz-UZ')+(current?' · Joriy':' · Tiklash'),()=>{
          if(confirm('Bu versiyani tiklaysizmi?'))send('scene-restore',{target:item.media,confirm:true});
        });
        restore.disabled=current;
        actions.append(restore);
      });
    }
  }
  dialog.onclose=()=>{
    [...players,thumb].forEach(p=>{p.pause();p.removeAttribute('src');p.load();});
    if(asset)URL.revokeObjectURL(asset);
    dialog.remove();
  };
  document.body.append(dialog);
  dialog.showModal();
  select(selected);
  strip.children[selected]?.scrollIntoView({inline:'center',block:'nearest'});
  images().catch(()=>{if(dialog.open)note.textContent='Miniatyuralar ochilmadi. Vaqt bo‘yicha tanlang.';});
}
