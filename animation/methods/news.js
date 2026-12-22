// QV Desk • resolution-independent broadcast graphics
const {rows,date,language}=design, ids=Object.keys(rows).map(Number).sort((a,b)=>a-b);
const W=w/Math.min(w,h)*1080,H=h/Math.min(w,h)*1080, vertical=H>W,wide=W>H;
const ink='#121417',coal='#22262c',paper='#f4f1e8',lemon='#f2cf1d',gold='#d4b064';
const tau=Math.PI*2,cl=x=>Math.min(1,Math.max(0,x)),ease=x=>1-(1-cl(x))**3;
const copy=({uz:['FAN','LAVHALAR','YAKUN','TAHLIL'],ru:['НАУКА','В ВЫПУСКЕ','ИТОГИ','ОБЗОР']})[language]||['SCIENCE','RUNDOWN','RECAP','BRIEF'];
let c;
function box(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function rule(x,y,a,b,color=gold,size=3){c.beginPath();c.moveTo(x,y);c.lineTo(a,b);c.strokeStyle=color;c.lineWidth=size;c.stroke()}
function circle(x,y,r,color,stroke=0){c.beginPath();c.arc(x,y,r,0,tau);if(stroke){c.strokeStyle=color;c.lineWidth=stroke;c.stroke()}else{c.fillStyle=color;c.fill()}}
function label(str,x,y,size,color=paper,max=W*.85,align='left',mono=false){
 c.font=(mono?'bold '+size+'px monospace':'900 '+size+'px "DejaVu Sans",sans-serif');
 c.textBaseline='middle';c.textAlign=align;c.fillStyle=color;c.fillText(str,x,y,max)
}
function local(x,y,draw){c.save();c.translate(x,y);draw();c.restore()}
function plate(x,y,s){
 local(x,y,()=>{
  c.scale(s,s);c.transform(1,0,-.18,1,0,0);
  box(-158,-66,316,132,lemon);box(-151,-66,12,132,ink);box(-132,-66,6,132,gold);
  label('QV',6,3,122,ink,214,'center')
 })
}
function skin(t){
 box(0,0,W,H,ink);
 for(let i=-5;i<14;i++){
  const x=(i+.18*Math.sin(t*.9))*W/8;
  rule(x,0,x-H*.45,H,i%3?'#16181c':'#1b1d20',W*.075)
 }
 for(let j=0;j<9;j++)rule(0,j*H/9,W,j*H/9,'#232529',1);
 const sheen=c.createLinearGradient(0,H,W,0);
 sheen.addColorStop(0,'#00000075');sheen.addColorStop(.63,'#12141728');sheen.addColorStop(1,'#d4b06419');
 box(0,0,W,H,sheen)
}
function bug(){
 plate(W-132,87,.48);label(copy[0],W-234,87,24,paper,260,'right',true)
}
function sting(t){
 skin(t);
 const a=ease((t-.12)/.32),b=ease((t-1.06)/.44),xx=W/2+(W/2-132)*b,yy=H/2+(87-H/2)*b;
 for(let i=0;i<2;i++){
  const x=W*1.5-W*2*cl((t-i*.06)/.42);
  rule(x,0,x-H*.23,H,i?gold:lemon,i?20:55)
 }
 if(t<.56)circle(W/2,H/2,400*a,gold,Math.max(1,12*(1-a)));
 plate(xx,yy,(1.65*a+.19*Math.sin(Math.PI*a))*(1-b)+.48*b);
 if(t>.42&&t<1.09)label('QUVONCH  /  '+copy[0],W/2,H/2+180,43,paper,W*.72*ease((t-.42)/.26),'center',true)
}
const list=ids.length>2?ids.slice(1,-1):ids;
const picks=[...new Set([list[0],list[Math.floor(list.length/2)],list[list.length-1]])];
function rundown(p,end){
 const x=wide?W*.38:W*.07,y=wide?H*.26:H*.34,rw=W-x-W*.07,rh=vertical?192:138;
 label(end?copy[2]:copy[1],W*.07,wide?H*.39:H*.18,wide?78:72,lemon,wide?W*.275:W*.85);
 label(date,W*.07,wide?H*.50:H*.255,36,paper,460,'left',true);
 picks.forEach((id,j)=>{
  const v=ease((p-.105*j)/.29),cy=y+j*(rh+18);
  local(x+(1-v)*rw*.23,cy,()=>{
   c.scale(1,.28+.72*v);box(0,0,rw,rh,coal);box(0,0,118,rh,lemon);
   label(String(j+1).padStart(2,'0'),59,rh/2,61,ink,99,'center');
   label(rows[id].title,143,rh*.43,47,paper,rw-235);
   label(rows[id].category.toUpperCase(),143,rh*.76,23,gold,rw-230,'left',true);
   if(end&&p>j*.14+.08){rule(rw-72,rh*.5,rw-54,rh*.64,lemon,8);rule(rw-54,rh*.64,rw-22,rh*.32,lemon,8)}
   box(118,0,(rw-118)*v,4,gold)
  })
 })
}
function strap(r,old,phase){
 const x=W*.05,y=H*.825,sw=wide?W*.69:W*.90,sh=vertical?164:112;
 box(x,y-54,345,54,old.category!==r.category&&phase<.55?paper:lemon);label(r.category.toUpperCase(),x+16,y-26,30,ink,312);
 box(x,y,sw,sh,paper);box(x+sw-118,y,118,sh,coal);
 label('QV',x+sw-59,y+sh/2,48,lemon,90,'center');
 c.save();c.beginPath();c.rect(x,y,sw-118,sh);c.clip();
 function lines(card,dy){
  label(card.title,x+24,y+sh*.35+dy,vertical?53:49,ink,sw-166);
  label(card.detail,x+24,y+sh*.75+dy,vertical?33:27,'#6e5a1e',sw-166);
 }
 if(phase<1)lines(old,-phase*sh);
 lines(r,(1-phase)*sh);c.restore();
 label(r.source,wide?W*.956:x+sw,wide?y+sh*.5:y+sh+31,23,gold,wide?W*.21:sw,'right',true)
}
function graphic(r,p,t){
 const x=W*.08,y=H*.445,sw=W*.84,v=ease(p/.44);
 label(copy[3]+'   /   '+date,x,90,27,gold,W*.5,'left',true);
 const number=(cx,cy,m)=>{label(r.value,cx,cy,vertical?145:157,lemon,m,'center');label(r.unit,cx,cy+122,43,paper,m,'center',true)};
 const cx=wide?W*.69:W*.5,cy=wide?y:H*.565;
 if(r.kind==='board'){
  const n=r.value.length,tw=Math.min(sw/n,vertical?181:202);
  local(W/2-tw*n/2,y-140,()=>{
   [...r.value].forEach((ch,j)=>{
    const jx=j*tw,phase=ease((p-.28*j/n)/.38);
    box(jx,0,tw-7,256,coal);box(jx,0,tw-7,7,lemon);
    for(let k=0;k<2;k++)local(jx,128,()=>{
     c.beginPath();c.rect(0,k?0:-128,tw,128);c.clip();
     c.scale(1,k?Math.max(.01,phase):1);
     label(ch,tw*.48,0,181,paper,tw*.81,'center')
    });
    box(jx,126,tw-7,5,ink)
   })
  });
  label(r.unit,W/2,y+203,53,gold,sw,'center',true)
 }else if(r.kind==='file'){
  const width=Math.min(790,sw);
  local(W/2+(v-1)*sw*.53,y+80*(1-v),()=>{
   c.rotate(-.08*(1-v));box(-width/2,-234,width,468,paper);box(-width/2,-234,width,74,lemon);
   label(r.category.toUpperCase(),-width/2+34,-197,31,ink,width-68,'left',true);
   label(r.value,0,-44,110,ink,width-80,'center');label(r.unit,0,65,42,ink,width-80,'center');
   for(let i=0;i<3;i++)box(-width/2+42,132+i*23,(width-84)*[1,.78,.54][i]*ease((p-.14*i)/.42),5,'#aaa99d')
  })
 }else if(r.kind==='verdict'){
  local(W/2,y,()=>{
   c.rotate(-.098);const z=1+.55*(1-ease(p/.23));c.scale(z,z);
   const m=Math.min(sw*.93,1020);
   for(let d of [0,14]){c.strokeStyle=lemon;c.lineWidth=d?3:10;c.strokeRect(-m/2+d,-137+d,m-2*d,274-2*d)}
   label(r.value,0,0,133,lemon,m-75,'center');
   label(r.unit,0,222,45,paper,m,'center',true)
  })
 }else{
  if(!wide&&!vertical){
   label(r.value+'  /  '+r.unit,W/2,237,57,lemon,sw,'center')
  }else number(wide?W*.265:W*.5,wide?y-58:H*.263,wide?W*.38:sw);
  local(cx,cy,()=>{
   const m=wide?W*.4:sw*.91;
   if(r.kind==='cart'){
    rule(-m/2,102,m/2,102,paper,5);
    local(-m*.31+p*p*m*.62,0,()=>{
     box(-107,-20,214,78,lemon);
     for(let sign of [-1,1]){circle(64*sign,74,26,gold);circle(64*sign,74,10,ink)}
     rule(-195,15,-115,15,paper,9);rule(-115,15,-141,-8,paper,8);rule(-115,15,-141,38,paper,8)
    })
   }else if(r.kind==='moon'){
    circle(0,0,185,gold);circle(-17,-10,168,paper);
    for(let k=0;k<9;k++){const a=k*2.4,r=45+10*k;
     circle(Math.cos(a)*r-15,Math.sin(a)*r,12+10*(k%3),'#c5c0b5')}
    const a=-2+p*2.4;circle(222*Math.cos(a),222*Math.sin(a),15,lemon)
   }else if(r.kind==='bars'){
    box(-m/2,-53,m,106,coal);box(-m/2,-53,m*v*r.fraction,106,lemon);
    for(let j=0;j<=10;j++)rule(-m/2+m*j/10,62,-m/2+m*j/10,82,gold,3);
    label('0',-m/2,122,30);label('100%',m/2,122,30,paper,130,'right')
   }else if(r.kind==='orbit'){
    for(let i=0;i<3;i++)circle(0,0,105+i*50,'#645b3a',3);
    circle(0,0,72,lemon);circle(-14,-10,50,'#fae269');
    const a=t*.75-2;circle(205*Math.cos(a),205*Math.sin(a),35,paper);
    circle(205*Math.cos(a)+8,205*Math.sin(a)+7,24,gold)
   }else if(r.kind==='wave'){
    for(let j=0;j<96;j++){
     const amp=(.1+.9*Math.abs(Math.sin(j*.14-t*3)))*Math.sin(Math.PI*j/96)*200;
     box(-m/2+j*m/96,-amp,m/145,amp*2,j<96*p?lemon:paper)
    }
   }else if(r.kind==='dial'){
    circle(0,0,210,coal);for(let i=0;i<60;i++){const a=tau*i/60;circle(186*Math.cos(a),186*Math.sin(a),i%5?3:7,paper)}
    c.beginPath();c.arc(0,0,163,-tau/4,tau*p-tau/4);c.strokeStyle=lemon;c.lineWidth=14;c.stroke();
    rule(0,0,155*Math.sin(tau*p),-155*Math.cos(tau*p),gold,9);circle(0,0,18,lemon)
   }else{
    for(let j=0;j<=50;j++)circle(m*(j/50-.5),65-215*Math.sin(Math.PI*j/50),5,j/50<p?lemon:gold);
    circle(m*(p-.5),65-215*Math.sin(Math.PI*p),15,paper);
    for(let sign of [-1,1]){circle(sign*m/2,65,33,lemon);circle(sign*m/2,65,18,ink)}
   }
  })
 }
 box(x,H*.743,sw,3,coal);box(x,H*.743,sw*p,3,gold);
}
function draw(j,p,t){
 const r=rows[ids[j]];
 skin(j+p);bug();
 if(j===0&&ids.length>=3){
  if(t<1.5)sting(t);else rundown(cl((p-.22)/.78),false)
 }else if(j===ids.length-1&&ids.length>=3){
  rundown(p,true);
  if(p>.78){
   c.save();const x=W*(1-ease((p-.78)/.17));
   c.beginPath();c.moveTo(x,-1);c.lineTo(W,-1);c.lineTo(W,H);c.lineTo(x-H*.22,H);c.closePath();c.clip();
   skin(t);plate(W*.5,H*.46,1.6);label('QUVONCH   /   '+copy[0],W*.5,H*.46+177,42,paper,W*.8,'center',true);c.restore()
  }
 }else graphic(r,p,t)
}
return (ctx,index,p,t)=>{
 c=ctx;c.scale(w/W,h/H);const j=ids.indexOf(index);
 if(j>0&&t<.3){
  draw(j-1,.999,4);const x=(W+116)*ease(t/.3);
  c.save();c.beginPath();c.rect(0,0,x,H);c.clip();draw(j,p,t);c.restore();
  box(x-100,0,80,H,lemon);box(x-20,0,6,H,ink);box(x-14,0,14,H,gold)
 }else draw(j,p,t)
 // The story wipe passes behind the persistent headline rail.
 if(ids.length>=3&&j>0){
  const end=j===ids.length-1,first=j===1;
  const r=rows[ids[end?j-1:j]],prev=first||end?r:rows[ids[j-1]];
  const u=cl(t/.32),phase=u*u*(3-2*u);
  c.save();
  if(first||end)c.translate(0,H*.28*(first?1-phase:phase));
  strap(r,prev,first||end?1:phase);c.restore()
 }else if(ids.length<3)strap(rows[index],rows[index],1)
}
