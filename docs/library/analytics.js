const repo='nizomovakmal2525-cpu/Quvonch_projects';
const num=n=>Number(n).toLocaleString('uz-UZ');
const node=(tag,text='',cls='')=>{
  const e=document.createElement(tag);
  e.className=cls;
  e.textContent=text;
  return e;
};
function link(text,url){
  const a=node('a',text);
  a.href=url;
  a.target='_blank';
  a.rel='noopener noreferrer';
  return a;
}
const clock=new Intl.DateTimeFormat('uz-UZ',{timeZone:'Asia/Tashkent',hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
const metric=(label,value)=>{
  const box=node('div');
  box.append(node('small',label),node('strong',value));
  return box;
};
const sum=(rows,key)=>rows.reduce((n,r)=>n+r[key],0);
const net=r=>r.subscribersGained-r.subscribersLost;
const signed=n=>(n>0?'+':'')+num(n);
const clean=s=>s.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
function ranking(title,rows,key){
  const box=node('div','','statBox');
  box.append(node('h3',title),node('small','Video soni · Har biriga o‘rtacha ko‘rish'));
  const groups=new Map();
  for(const row of rows){
    const name=key(row);
    if(!name)continue;
    const group=groups.get(name)||[];
    group.push(row);
    groups.set(name,group);
  }
  const sorted=Array.from(groups,([name,g])=>[name,g.length,Math.round(sum(g,'views')/g.length)])
    .sort((a,b)=>b[2]-a[2]);
  for(const [name,count,avg] of sorted){
    const line=node('div','','statRank');
    line.append(node('span',name),node('small',num(count)+' ta'),node('b',num(avg)));
    box.append(line);
  }
  if(!sorted.length)box.append(node('p','Mos ma’lumot yo‘q.'));
  return box;
}

function retention(curve,duration){
  const box=node('div','','statCurve');
  box.append(node('b','Tomoshabinlarni ushlab qolish · 28 kun'));
  if(!duration||!curve?.length){
    box.append(node('p','Bu video uchun grafik mavjud emas. Grafiklar 7 va 28 kunlik TOP 10 uchun so‘raladi.'));
    return box;
  }
  const label=([x,y])=>Math.round(x*duration)+' s · '+(y*100).toFixed(1)+'%';
  const plot=node('div','','statPlot');
  const max=Math.max(1,...curve.map(p=>p[1]));
  let drop=0,at=0;
  curve.forEach((point,i)=>{
    const bar=node('span');
    bar.title=label(point);
    bar.style.height=100*point[1]/max+'%';
    plot.append(bar);
    if(i && curve[i-1][1]-point[1]>drop){
      drop=curve[i-1][1]-point[1];
      at=i;
    }
  });
  const readout=node('output',label(curve[at]));
  const slider=node('input');
  slider.setAttribute('aria-label','Video bo‘ylab ko‘rish ulushi');
  slider.type='range';
  slider.min=0;
  slider.max=curve.length-1;
  function select(i){
    plot.children[slider.value]?.classList.remove('point');
    slider.value=i;
    plot.children[i].classList.add('point');
    readout.textContent=label(curve[i]);
  }
  slider.oninput=()=>{
    plot.querySelector('.point')?.classList.remove('point');
    select(+slider.value);
  };
  select(at);
  box.append(plot,slider,readout);
  if(drop>0)box.append(node('small','Eng katta pasayish taxminan '+Math.round(curve[at][0]*duration)+'-soniyada · '+(drop*100).toFixed(1)+' foiz punkt'));
  return box;
}

export function render(root,data,catalog,period='28',all=false){
  const {days,videos,start}=data.periods[period];
  const heading=node('div','','line');
  heading.append(node('b',data.channel));
  const options=node('div','','statOptions');
  for(const n of ['7','28']){
    const tab=node('button',n+' kun');
    tab.setAttribute('aria-pressed',n===period);
    tab.onclick=()=>render(root,data,catalog,n);
    options.append(tab);
  }
  heading.append(options);
  const updated=new Date(data.updated);
  root.replaceChildren(heading,node('small',start+' — '+data.end+' · YouTube kunlari (PT) · Yangilandi '+updated.toLocaleDateString('uz-UZ',{timeZone:'Asia/Tashkent'})+' '+clock.format(updated)+' (Toshkent)'));
  if(Date.now()-updated>86400000)root.append(node('p','Hisobot 24 soatdan beri yangilanmagan. GitHub Actions holatini tekshiring.'));
  const cards=node('div','','statCards');
  cards.append(metric('Ko‘rishlar',days.length?num(sum(days,'views')):'—'),
    metric('Obunachi o‘zgarishi',days.length?signed(days.reduce((n,r)=>n+net(r),0)):'—'),
    metric('Tomosha daqiqalari',days.length?num(sum(days,'estimatedMinutesWatched')):'—'),
    metric('Jami obunachi',data.subscribers!=null?'≈ '+num(data.subscribers):'—'));
  root.append(cards);
  if(days.length<+period)root.append(node('p',days.length+' kun uchun ma’lumot mavjud. YouTube hisobotlari kechikishi mumkin.'));
  if(days.length){
    const chart=node('div','','statBox');
    const plot=node('div','','statPlot');
    const info=node('output');
    const peak=Math.max(...days.map(d=>d.views),1);
    function show(d){
      info.textContent=d.day+' · '+num(d.views)+' ko‘rish · +'+num(d.subscribersGained)+' / −'+num(d.subscribersLost)+' obunachi';
    }
    chart.append(node('h3','Kunlik ko‘rishlar'),info,plot);
    for(const d of days){
      const bar=node('button');
      bar.setAttribute('aria-label',d.day+' · '+num(d.views));
      bar.style.height=(100*d.views/peak)+'%';
      bar.onfocus=bar.onclick=bar.onmouseenter=()=>show(d);
      plot.append(bar);
    }
    show(days.at(-1));
    const dates=node('small','','line');
    dates.append(node('span',days[0].day),node('span',days.at(-1).day));
    chart.append(dates);
    root.append(chart);
  }
  if(!videos.length){
    root.append(node('p','Bu davrda video hisoboti mavjud emas.'));
    return;
  }
  const topics=new Map(catalog.map(v=>[clean(v.title),v.category.name]));
  const meta=r=>data.meta[r.video];
  const groups=node('div','','statGroups');
  groups.append(ranking('Kategoriyalar',videos,r=>topics.get(clean(meta(r)?.title||''))),
    ranking('Chiqish soati · Toshkent',videos,r=>meta(r)?.at?clock.format(new Date(meta(r).at)).slice(0,2)+':00':null));
  root.append(groups,node('small','Kategoriya kutubxonadagi nom bilan moslashtiriladi. Soat bo‘yicha farqqa video yoshi va mavzusi ham ta’sir qiladi.'));
  const list=node('div','','statBox');
  const top=node('div','','line');
  top.append(node('h3',all?'Barcha videolar · '+videos.length:'TOP 10 · Ko‘rishlar'));
  if(videos.length>10){
    const toggle=node('button',all?'TOP 10':'Barchasi ('+videos.length+')');
    toggle.onclick=()=>render(root,data,catalog,period,!all);
    top.append(toggle);
  }
  list.append(top,node('small','Batafsil ko‘rish uchun video nomini bosing.'));
  videos.slice(0,all?videos.length:10).forEach((r,i)=>{
    const item=node('details');
    const summary=node('summary');
    summary.append(node('span',(i+1)+'. '+(meta(r)?.title||r.video)),node('b',num(r.views)));
    item.append(summary,node('p',num(r.likes)+' layk · '+num(r.averageViewDuration)+' s o‘rtacha tomosha · '+signed(net(r))+' obunachi'),
      retention(data.curves[r.video],meta(r)?.seconds),
      link('YouTube’da ochish ↗','https://youtu.be/'+encodeURIComponent(r.video)));
    list.append(item);
  });
  root.append(list);
}

export async function loadStats(sync){
  const url='https://raw.githubusercontent.com/'+repo+'/youtube-state/analytics.bin';
  const response=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(15000)});
  if(response.status===404)return null;
  if(!response.ok)throw Error('Network');
  const raw=await response.arrayBuffer();
  const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode('youtube-analytics:'+sync));
  const key=await crypto.subtle.importKey('raw',hash,'AES-GCM',false,['decrypt']);
  const result=await crypto.subtle.decrypt({name:'AES-GCM',iv:raw.slice(0,12)},key,raw.slice(12));
  return JSON.parse(new TextDecoder().decode(result));
}

export async function report(root,sync,catalog){
  const data=await loadStats(sync);
  if(!data){
    const box=node('div','','statBox');
    box.append(node('h3','Kanal statistikasini ulash'),
      node('p','1. Quvonch Studio loyihasida YouTube Analytics API xizmatini yoqing.'),
      link('Google Cloud ↗','https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com?project=quvonch-studio'),
      node('p','2. Google Auth Platform → Clients orqali yangi Desktop app yarating va JSON faylini kompyuteringizga saqlang.'),
      link('Clients ↗','https://console.cloud.google.com/auth/clients?project=quvonch-studio'),
      node('p','3. ZIP arxivini to‘liq oching. Boshlash.cmd orqali JSON faylini tanlang va kanalingiz statistikasini o‘qishga ruxsat bering.'),
      link('Windows uchun yuklab olish ↓','https://raw.githubusercontent.com/'+repo+'/main/youtube/Quvonch-Analytics.zip'),
      node('p','4. Hisobot tayyor bo‘lgach, yuqoridagi yangilash tugmasini bosing.'),
      link('Hisobot holati ↗','https://github.com/'+repo+'/actions/workflows/analytics.yml'));
    root.replaceChildren(box);
    return;
  }
  render(root,data,catalog);
}
