import {ideaStore} from './idea-sync.js?v=3';
const defaults={count:10,start:'01:00',target:50,daily:8000,monthly:50000,reserve:500,enabled:false,telegram:false,mode:'random',manual:[]};
const node=(tag,text,cls='')=>Object.assign(document.createElement(tag),{textContent:text,className:cls});
const fmt=v=>v==null?'—':Number(v).toLocaleString('uz-UZ',{maximumFractionDigits:2});
const modes={random:'Tasodifiy',smart:'Smart AI',manual:'Qo‘lda tanlash'};
const clock=ms=>new Date(ms).toLocaleString('uz-UZ',{timeZone:'Asia/Tashkent',hour:'2-digit',minute:'2-digit',day:'numeric',month:'short'});

export function setup(vault,catalog,uploaded,films){
  const guest=!!vault.reader;
  const dialog=node('dialog','','pilot');
  document.body.append(dialog);
  dialog.setAttribute('aria-label','AI Autopilot');
  dialog.innerHTML=`<div class="pilotHead"><div><small>QUVONCH STUDIO · TOSHKENT</small><h2>AI Autopilot</h2></div>
    <button type="button" data-refresh>Yangilash</button><button type="button" aria-label="Yopish" data-close>✕</button></div>
    <div class="pilotBody"></div><div class="pilotNote" role="status"></div>`;
  const $=s=>dialog.querySelector(s), body=$('.pilotBody'), note=$('.pilotNote');
  let store,busy=false;
  $('[data-close]').onclick=()=>dialog.close();
  $('[data-refresh]').onclick=()=>open();
  function card(parent,title){
    const box=node('section','');
    box.append(node('h3',title));
    parent.append(box);
    return box;
  }
  function draw(state,c,online){
    const p=state.pilot||{};
    body.replaceChildren();
    const metrics=node('div','','pilotMetrics');
    body.append(metrics);
    if(p.stocks?.short!=null)body.append(node('p','Yuklashga tayyor   ·   Shorts '+p.stocks.short+'   /   Long '+p.stocks.long));
    for(const [label,value] of [['Bugun tayyor',p.created],['YouTube’ga yuborildi',p.uploaded],['Zaxira',p.stock],['Qo‘lda navbatda',p.pending]]){
      const item=node('div',label);
      item.append(node('strong',fmt(value)));
      metrics.append(item);
    }
    body.append(node('p',(p.status||(c.enabled?'Yaratish yoqilgan':'Yaratish o‘chiq'))+
      (p.updated?' · Server '+clock(p.updated*1000):' · Server hisoboti kutilmoqda'),'pilotStatus'));
    const form=node('form','');
    body.append(form);
    const production=card(form,'01   Video yaratish');
    production.append(node('p','Smart AI · English · Bella · 1080p · 30 fps'));
    function fields(parent,defs){
      const grid=node('div','','pilotFields');
      parent.append(grid);
      for(const [name,title,max] of defs){
        const label=node('label',title);
        const input=document.createElement('input');
        input.name=name;
        input.type=name==='start'?'time':'number';
        if(max){input.min=name==='reserve'?0:1;input.max=max;}
        input.required=true;
        input.value=c[name];
        label.append(input);
        grid.append(label);
      }
    }
    function toggle(box,key,text){
      const label=node('label',text,'pilotToggle');
      const el=Object.assign(document.createElement('input'),{type:'checkbox',name:key,checked:c[key]});
      label.prepend(el);
      box.append(label);
    }
    const formats={short:'Shorts · ≈55 s',long:'Long · ≈180 s',mix:'Navbat bilan · ≈55 s va ≈180 s'};
    if(guest){
      production.append(node('p',c.engine==='opAuto'?'Gemini · 77 usul':'Gemini · 5 uslub'));
      production.append(node('p',formats[c.format||'short']));
      production.append(node('p',c.start+' dan · kuniga '+c.count+' tagacha · zaxira '+c.target+' ta'));
    }else{
      const format=node('select','');
      format.name='format';
      format.setAttribute('aria-label','Avtomatik video formati');
      for(const [key,title] of Object.entries(formats))format.add(new Option(title,key));
      format.value=c.format||'short';
      const engine=node('select','');
      engine.name='engine';
      engine.setAttribute('aria-label','Animatsiya usullari');
      engine.add(new Option('Gemini · 5 uslub','auto'));
      engine.add(new Option('Gemini · 77 usul va kadr tekshiruvi','opAuto'));
      engine.value=c.engine||'auto';
      production.append(format,engine);
      toggle(production,'enabled','Avtomatik yaratish');
      fields(production,[['start','Toshkent vaqti'],['count','Kuniga, dona',20],['target','Zaxira, dona',500]]);
      production.append(node('p','Belgilangan vaqtdan keyingi server tekshiruvida boshlanadi. Zaxira to‘lsa yoki limitga yetsa to‘xtaydi.'));
      const money=card(form,'02   Vibi kreditlari');
      money.append(node('strong','Balans '+fmt(state.balance)+' · ≈ '+fmt(p.remaining)+' ta Shorts'),
        node('p','Bugun '+fmt(p.spent)+' · Shu oy '+fmt(p.month)+' / '+fmt(c.monthly)));
      const meter=document.createElement('progress');
      meter.max=c.monthly;meter.value=p.month||0;
      money.append(meter);
      fields(money,[['daily','Kunlik limit',50000],['monthly','Oylik limit',50000],['reserve','Minimal qoldiq',10000000]]);
      money.append(node('p','Oylik chegara 50 000 kredit. Studio’dagi qo‘lda yaratilgan videolar sarfi ham hisoblanadi. Limit faqat Autopilotni to‘xtatadi.'));
    }
    const queue=card(form,'YouTube · video tanlash');
    const calendar=node('button','Yuklash vaqti va navbat ↗');
    calendar.type='button';
    calendar.onclick=()=>{dialog.close();document.getElementById('autoOpen').click();};
    queue.append(calendar);
    let manual=[...(c.manual||[])];
    queue.append(node('p','AI yaratish yoqilganda tasodifiy va Smart AI navbatlari tanlangan formatdan oladi. Aralash rejim ikkala kutubxonadan, qo‘lda tanlash esa siz belgilagan ro‘yxatdan foydalanadi.'));
    if(guest)queue.append(node('p',modes[c.mode]));
    else{
      const select=document.createElement('select');
      select.name='mode';
      select.setAttribute('aria-label','YouTube tanlash usuli');
      for(const [key,label] of Object.entries(modes))select.add(new Option(label,key));
      select.value=c.mode;
      const list=node('div','','pilotList');
      const seen=new Set([...uploaded(),...(p.blocked||[])]);
      const pool=catalog().filter(r=>!seen.has(r.src)&&(!r.src.startsWith('films/')||r.eligible));
      manual=manual.filter(src=>pool.some(r=>r.src===src));
      const desc=node('p','');
      function explain(){
        list.hidden=select.value!=='manual';
        desc.textContent=({manual:'Belgilangan tartibda · '+manual.length+' ta. Ro‘yxat tugasa yuklash kutadi.',
          random:'Videolar har kun uchun tasodifiy tanlanadi.',smart:'Oxirgi 28 kunlik natijalar va raqobatchi trendlariga mos mavzular avval chiqadi.'})[select.value];
      }
      function render(){
        list.replaceChildren();
        for(const r of pool){
          const pos=manual.indexOf(r.src);
          const label=node('label',(Number(r.seconds)>120?'Long · ':'Shorts · ')+(pos<0?'':(pos+1)+'. ')+r.title);
          const input=Object.assign(document.createElement('input'),{type:'checkbox',checked:pos>=0});
          input.onchange=()=>{if(input.checked)manual.push(r.src);else manual.splice(pos,1);render();explain();};
          label.prepend(input);list.append(label);
        }
      }
      select.onchange=explain;render();explain();
      queue.append(select,desc,list,node('p','Yaratishni o‘chirish YouTube jadvalini o‘zgartirmaydi. Avval rejalangan videolar o‘z vaqtida chiqadi.'));
      const tg=card(form,'Telegram');
      toggle(tg,'telegram','Bildirishnomalar va kunlik hisobot');
      tg.append(node('p',p.connected?'Bot sozlangan':'GitHub Actions uchun TELEGRAM_BOT_TOKEN va TELEGRAM_CHAT_ID kerak.'));
      const save=node('button','Sozlamalarni saqlash','pilotSave');
      save.type='submit';save.disabled=!online;
      form.append(save);
      form.onsubmit=async e=>{
        e.preventDefault();
        save.disabled=true;
        note.textContent='Yuborilmoqda…';
        const next={...c,id:'settings',manual};
        for(const el of form.elements)if(el.name)next[el.name]=el.type==='number'?el.valueAsNumber:el.type==='checkbox'?el.checked:el.value;
        try{
          if(!await store.refresh())throw Error();
          const ok=await store.save([next]);
          c=store.rows.get('settings');
          note.textContent=ok?'Sozlama yuborildi. Server tasdig‘i keyingi tekshiruvda.':'Qurilmada saqlandi. Internetga ulangach yangilang.';
        }catch{note.textContent='Saqlanmadi. Yangilang va qayta urinib ko‘ring.';}
        finally{save.disabled=false;}
      };
    }
    if(!guest){
      const stats=card(body,'Uslublar · oxirgi 28 kun');
      const names={classic:'Quvonch Classic',scale:'Kosmik masshtab',stick:'Qahramon',micro:'Mikroskop',wave:'To‘lqinlar',blueprint:'Texnik chizma'};
      for(const [key,name] of Object.entries(names)){
        const item=p.styleStats?.[key];
        stats.append(node('p',name+' · '+(item?item.n+' ta video · '+fmt(item.views)+' ko‘rish · o‘rtacha '+fmt(item.views/item.n)+' · '+fmt(item.gained)+' yangi obunachi':'Statistika kutilmoqda')));
      }
      stats.append(node('p','Gemini mavzuga mos uslublar orasidan tanlashda kamida ikkita videoning o‘rtacha ko‘rishlarini hisobga oladi.'));
    }
    const jobs=card(body,'Ish jarayoni');
    for(const j of Object.values(state.jobs||{}).sort((a,b)=>b.created-a.created).slice(0,8))
      jobs.append(node('p',j.title+' · '+j.stage+' · '+j.progress+'%'));
    if(!jobs.querySelector('p'))jobs.append(node('p','Hozircha buyurtma yo‘q.'));
    const history=card(body,'Kunlik hisobot');
    for(const [day,v] of Object.entries(p.history||{}).reverse())
      history.append(node('p',day+' · '+v.created+' tayyor · '+v.uploaded+' yuklandi · '+v.stock+' zaxira'+(guest?'':' · '+fmt(v.spent)+' kredit')));
    history.append(node('h3','Eng yaxshi mavzular · 28 kun'));
    for(const t of p.best||[])history.append(node('p',t));
    if(!p.best?.length)history.append(node('p','Analytics ma’lumoti kutilmoqda.'));
    note.textContent=guest?'Faqat ko‘rish':!online?'Aloqa yo‘q yoki eski ma’lumot. Yangilang.':
      c.version!==p.ack?'Server tasdig‘i kutilmoqda':'Sozlamalar sinxronlangan';
  }
  async function open(){
    if(busy)return;
    busy=true;
    if(!dialog.open)dialog.showModal();
    note.textContent='Yangilanmoqda…';
    body.replaceChildren();
    try{
      const task=films.load();
      let ok=false;
      if(!guest){
        store??=await ideaStore('autopilot:'+vault.sync);
        ok=await store.refresh();
      }
      const state=await task;
      const local=store?.rows.get('settings'), remote=state.pilot?.config;
      draw(state,local||remote||defaults,ok&&!state.offline&&!!remote&&(local?.changed||0)>=(remote?.changed||0));
    }catch{note.textContent='Panel yuklanmadi. Qayta yangilang.';}
    finally{busy=false;}
  }
  return open;
}
