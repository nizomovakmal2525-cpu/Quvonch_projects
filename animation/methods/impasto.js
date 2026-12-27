// Opaque plates, with a separate pigment height per supersample.
const S=Math.min(w,h)/1000,W=w/S,H=h/S,wide=w>h,pi=Math.PI,tau=2*pi;
const clamp=x=>Math.min(1,Math.max(0,x)),smooth=x=>clamp(x)**2*(3-2*clamp(x));
const P={ink:'#10172c',shadow:'#203457',slate:'#536991',blue:'#306baa',aqua:'#7bc6c3',gold:'#ffc148',red:'#f05431',cream:'#fff1bd'};
const palettes={
 midnight:['#0f122b','#19234a','#203460','#334574','#5a5e89','#946978'],
 blue:['#102049','#1f4384','#2769aa','#3f9faf','#a5d5c9','#f1d591'],
 amber:['#283561','#714861','#c46954','#ef9755','#f8c05b','#ffe995'],
 scarlet:['#1f1b49','#622948','#ac3540','#e85434','#fd9c3d','#ffcf57'],
 dusk:['#191435','#34305d','#62528d','#997699','#d98b7e','#f4ad7d']};
let seed=123,c;
const roll=()=> (seed=seed*16807%2147483647)/2147483647;
function canvas(x,y){const el=document.createElement('canvas');el.width=Math.ceil(x);el.height=Math.ceil(y);return el.getContext('2d',{willReadFrequently:true})}
function path(color,...pts){
 c.fillStyle=P[color]||color;c.beginPath();
 for(let i=0;i<pts.length;i+=2)c.lineTo(pts[i],pts[i+1]);
 c.closePath();c.fill()
}
function rect(k,x,y,a,b){c.fillStyle=P[k]||k;c.fillRect(x,y,a,b)}
function disk(k,x,y,r,b=r){c.fillStyle=P[k]||k;c.beginPath();c.ellipse(x,y,r,b,0,0,tau);c.fill()}
function line(k,d,...pts){
 c.beginPath();for(let i=0;i<pts.length;i+=2)c.lineTo(pts[i],pts[i+1]);
 c.strokeStyle=P[k]||k;c.lineWidth=d;c.stroke()
}
function place(x,y,z,theta,fn){c.save();c.translate(x,y);c.rotate(theta);c.scale(z,z);fn();c.restore()}
// A dab can only displace pigment within its own silhouette. Pressure slopes
// across the blade and pools at the dragged edge and at the lifted tip.
function knife(o,size,wet){
 const a=o.canvas.width,b=o.canvas.height,img=o.getImageData(0,0,a,b),v=img.data;
 const under=new Uint32Array(v.buffer.slice(0)),heights=new Float32Array(a*b);
 for(let pass=0;pass<2;pass++){
  const R=size*(pass?.41:1);
  for(let j=0;j<b+R;j+=R*.71)for(let i=0;i<a+R;i+=R*1.41){
   const x=Math.min(a-1,Math.floor(i+roll()*R)),y=Math.min(b-1,Math.floor(j+roll()*R*.65)),at=y*a+x;
   if(!v[4*at+3])continue;
   const id=under[at],r=R*(.76+roll()*.51),len=r*(1.8+1.1*roll());
   const slope=(roll()-.5)*.46,light=1+(roll()-.5)*.21,tilt=(roll()-.5)*.68;
   const ridge=.74+.16*roll(),pressure=.7+.62*roll(),cut=roll()*.3;
   for(let xx=Math.max(0,Math.floor(x-len*.66));xx<Math.min(a,x+len*.66);xx++){
    const y0=y+slope*(xx-x);
    for(let yy=Math.max(0,Math.floor(y0-r*.5));yy<Math.min(b,y0+r*.5);yy++){
     const pos=yy*a+xx;
     if(under[pos]!==id)continue;
     const f=(yy-y0)/r+.5,u=(xx-x+(f-.5)*r*tilt)/len+.5;
     if(f<0||u<0||u>1-cut*((yy%7===0)?.49:.04))continue;
     const edge=Math.max(0,1-Math.abs(f-ridge)*12),lip=Math.max(0,1-Math.abs(u-.947)*28);
     const z=pressure*(.22+.54*f+.44*edge+.32*lip+.067*Math.sin(f*32));
     heights[pos]=z+.17*heights[pos];
     const mix=light+(f>.56&&f<.65?.06:0);
     for(let k=0;k<3;k++)v[pos*4+k]=((id>>>(k*8))&255)*mix+(k===0?3:-1)*f
    }
   }
  }
 }
 for(let n=a+1;n<a*b;n++){
  if(!v[n*4+3])continue;
  const nx=heights[n]-heights[n-1],ny=heights[n]-heights[n-a];
  const l=(.54*nx+.73*ny),gloss=Math.max(0,l-.1)*(wet?66:32);
  for(let k=0;k<3;k++)v[n*4+k]=v[n*4+k]*(1+l*.54)+gloss
 }
 o.putImageData(img,0,0);
 const out=canvas(a/2,b/2);out.drawImage(o.canvas,0,0,a/2,b/2);return out.canvas
}
function reflection(x,y,len,col,width){
 for(let j=0;j<39;j++){
  const u=j/39,b=width*(.1+roll())*(1-.58*u);
  rect(j%5?col:'cream',x-b*.5+(roll()-.5)*width*(.35+u),y+u*len,b,2+roll()*7)
 }
}
function blocks(x,y,width,height,lit){
 rect('ink',x,y-height,width,height);
 rect('shadow',x,y-height,width*.2,height);
 for(let j=15;j<height-15;j+=23)for(let i=10;i<width-9;i+=15){
  const on=roll()<lit;
  rect(on?(roll()<.4?'gold':'cream'):'shadow',x+i,y-height+j,7,11)
 }
}
function peaks(y,r){
 for(let j=-1;j<7;j++){
  const x=j*W/5,s=r*(.44+roll()*.57);
  path('slate',x-s,y,x,y-s,x+s,y);
  path('shadow',x,y-s,x+s,y,x-s*.16,y);
  path('cream',x-s*.4,y-s*.6,x,y-s,x+s*.35,y-s*.65,x+s*.02,y-s*.73,x-s*.12,y-s*.57,x-s*.21,y-s*.69)
 }
}
function sky(r){
 const tone=palettes[r.tone],y=H*.61;
 for(let i=0;i<6;i++){
  rect(tone[i],0,y*i/6,W,y/6+1);
  for(let j=0;j<110;j++){
   const a=roll()*W-90,d=y*i/6-58*roll()+23*Math.cos(a*.006+i*13);
   rect(tone[i],a,d,40+roll()*168,9+roll()*51)
  }
 }
 if(r.habitat==='space'){
  rect('#10132f',0,0,W,H);
  for(let i=0;i<700;i++)disk(i%7?'slate':'cream',roll()*W,roll()*H,roll()*2+.6)
  return
 }
 if(r.habitat==='interior'){
  rect('ink',0,0,W,H);for(let i=0;i<15;i++)rect(i%3?'shadow':'#16213b',i*W/15,0,W/15-5,H);
  rect('#341f2b',0,H*.67,W,H*.33);return
 }
 rect('ink',0,y,W,H-y);
 for(let i=0;i<200;i++)rect(i%4?'shadow':'#192848',roll()*W-80,y+roll()*H*.39,40+roll()*182,3+roll()*11);
 if(r.habitat==='city'){
  for(let x=-20;x<W;){const width=40+roll()*80;blocks(x,y,width,40+roll()*H*.17,r.subject==='skyline'?.5:.065);x+=width}
 }else if(['polar','hills'].includes(r.habitat)){
  peaks(y,300);
  if(r.habitat==='polar')for(let j=0;j<18;j++)rect('aqua',roll()*W,y+roll()*145,30+roll()*157,5+roll()*9)
 }else{
  for(let i=0;i<52;i++)rect(i%2?'slate':'blue',roll()*W-116,y+roll()*130,60+roll()*91,2+roll()*5)
 }
 if(['amber','scarlet'].includes(r.tone))reflection(W*.5,y,210,'gold',162)
}
function star(x,y,s,k){path(k,x-s,y,x-s*.15,y-s*.17,x,y-s*1.4,x+s*.18,y-s*.16,x+s,y,x+s*.15,y+s*.16,x,y+s*1.4,x-s*.17,y+s*.14)}
function sail(){
 path('ink',-218,45,224,45,147,115,-141,115);path('red',-214,45,218,45,190,66,-192,66);
 rect('cream',-14,-234,8,284);
 path('cream',-24,-219,-25,26,-180,26);path('gold',-1,-172,184,26,0,26);
 path('red',-5,-233,74,-219,-5,-204)
}
function tower(){
 path('shadow',-230,205,-153,143,71,132,141,182,235,213);
 path('cream',-81,171,-47,-101,47,-101,80,171);
 path('slate',23,-101,47,-101,80,171,36,171);
 for(let j=0;j<2;j++){const y=-50+j*102,d=54+j*12;path('red',-d,y,d,y,d+6,y+47,-d-6,y+47)}
 rect('ink',-68,-120,136,24);rect('ink',-49,-194,98,77);rect('gold',-39,-181,78,59);
 path('red',-72,-192,0,-236,72,-192);rect('ink',-4,-251,8,25);rect('ink',-16,122,32,47);rect('cream',-25,-170,26,39)
}
function object(r){
 const k=r.subject;
 switch(k){
 case 'custom':for(const [col,...a] of r.drawing)path(col,...a.map(n=>(n-50)*4.7));break;
 case 'skyline':case 'harbor':
 for(let x=-244;x<217;x+=52)blocks(x,87,51,74+roll()*184,k==='harbor'?.7:.3);
 for(let i=0;i<6;i++)reflection(i*75-196,91,122,i%2?'red':'gold',32);
 if(k==='harbor')place(10,96,.44,0,sail);break;
 case 'street':
 path('slate',-48,-86,48,-86,253,204,-253,204);
 for(const d of [-1,1])for(let j=1;j<=4;j++){const x=d*j*50,y=j*61-108;line('ink',9,x,y,x,y-j*74,x-d*36,y-j*74);disk('gold',x-d*36,y-j*74,5+j*2);reflection(x-d*21,y,39,'gold',21)}break;
 case 'bridge':
 for(const x of [-147,147])rect('ink',x,-180,16,307);
 for(let i=-220;i<230;i+=13){const a=Math.abs(i)<145?-138*(i/145)**2:-144+(Math.abs(i)-145)*1.85;line('shadow',4,i,a,i,42);disk('gold',i,a,4)}
 rect('ink',-260,32,520,24);rect('red',-260,35,520,6);break;
 case 'window':
 rect('ink',-185,-211,370,403);
 for(const x of [-164,8])for(const y of [-192,6])rect(y>0?'blue':'slate',x,y,156,168);
 disk(r.tone==='amber'?'gold':'cream',81,-120,44);rect('gold',-110,74,24,111);path('red',-98,74,-112,58,-96,13,-85,49);disk('cream',-98,56,7,15);break;
 case 'moon':disk('cream',0,0,175);disk('shadow',49,-41,154);star(-124,-136,15,'cream');break;
 case 'stars':case 'constellation':{
  const pts=[-224,-126,-136,-106,-60,-61,-12,-4,122,-38,206,69,51,123,-12,-4];
  if(k==='constellation')line('aqua',3,...pts);
  for(let i=0;i<pts.length;i+=2)star(pts[i],pts[i+1],14+roll()*17,'cream');break}
 case 'galaxy':
 for(let i=0;i<1550;i++){
  const x=roll()*518-259,y=(roll()+roll()+roll()-1.5)*(175-Math.abs(x)*.45);
  disk(i%5?'aqua':'cream',x,y-.58*x,roll()*2.8+1)
 }break;
 case 'dawn':case 'sun':case 'orbit':
 disk('red',0,0,175);disk('gold',-4,-9,163);disk('cream',-12,-15,144);
 if(k==='dawn')for(let i=0;i<9;i++)rect('shadow',-190,38+16*i,380,7+i);
 if(k==='orbit'){c.beginPath();c.ellipse(0,0,252,78,-.5,0,tau);c.strokeStyle=P.cream;c.lineWidth=4;c.stroke();disk('blue',220,-122,29)}break;
 case 'earth':
 disk('blue',0,0,187);disk('aqua',-33,-19,139);
 path('shadow',-181,-31,-144,-98,-80,-119,-12,-61,-17,-25,-60,-6,-53,69,-105,28);
 path('shadow',34,-126,110,-103,148,-48,96,2,42,-47);path('gold',-95,57,-41,78,10,92,-12,154,-43,135);
 line('cream',5,-89,-228,94,223);disk('cream',-65,-148,18);break;
 case 'mountain':case 'snow':
 path('ink',-277,155,-31,-194,272,155);path('slate',-31,-194,272,155,-21,99);
 path('cream',-158,-14,-31,-194,108,-29,25,-81,0,-36,-46,-91,-98,-29);
 if(k==='snow')for(let i=0;i<68;i++)disk('cream',roll()*484-242,roll()*360-180,1+roll()*5);break;
 case 'cabin':
 rect('ink',-176,-32,332,192);path('red',-216,-17,-29,-179,200,-17);rect('gold',-122,15,69,77);rect('gold',44,15,69,77);
 rect('shadow',-29,29,48,131);rect('ink',85,-158,34,92);line('cream',13,-216,-22,-29,-183,204,-22);break;
 case 'clock':
 disk('ink',0,0,207);disk('cream',0,0,186);
 for(let j=0;j<24;j++)place(0,0,1,j*pi/12,()=>rect('shadow',-3,-175,6,j%6?16:37));
 line('red',9,0,18,0,-140);line('ink',12,0,0,-56,-86);disk('gold',0,0,13);break;
 case 'clouds':case 'fog':
 for(let j=0;j<38;j++){const x=roll()*380-232,y=roll()*292-149;rect(j%3?'slate':'aqua',x,y,50+roll()*108,10+roll()*25)}
 break;
 case 'boat':sail();break;
 case 'lighthouse':case 'beam':tower();break;
 case 'lantern':rect('ink',-119,-150,238,334);rect('gold',-85,-124,170,266);path('red',-106,143,0,-116,53,67,86,143);disk('cream',0,79,39,63);path('red',-143,-150,0,-229,143,-150);break;
 case 'lens':
 for(let i=0;i<12;i++){disk(i%2?'blue':'aqua',0,0,210-i*15,229-i*16)}
 disk('gold',0,0,45);disk('cream',0,0,31);break;
 case 'rocks':for(let j=0;j<11;j++){const x=roll()*356-213,y=roll()*104;path('ink',x-50,y+54,x+8,y-132*roll(),x+89,y+54);rect('aqua',x,y+57,94,7)}break;
 case 'waves':for(let i=0;i<8;i++)for(let j=0;j<15;j++){const x=j*32-240,y=i*28+55*Math.cos(j*.5)-91;rect(i%3?'blue':'aqua',x,y,41,29);if(!i)rect('cream',x,y,33,7)}break;
 case 'chart':
 rect('slate',-250,-163,500,326);path('gold',-250,-163,-87,-163,-89,-90,-165,29,-250,67);
 path('aqua',210,-163,250,-163,250,163,24,163,127,10);
 line('cream',6,-209,108,-41,26,32,-55,176,-110);for(const [x,y] of [[-209,108],[-41,26],[32,-55],[176,-110]])disk('red',x,y,14);break;
 case 'bird':path('cream',-242,-122,-129,-100,0,0,140,-128,243,-138,17,55,-39,45);path('gold',-36,14,50,-9,99,3,4,21);break
 }
}
const cache=new Map();
function assets(i,r){
 if(cache.has(i))return cache.get(i);
 seed=241+i*703;
 const target=c;c=canvas(w*2,h*2);c.scale(2*S,2*S);sky(r);
 const bg=knife(c,77*S,r.habitat==='ocean');
 c=canvas(1200,1200);c.translate(600,600);c.scale(2,2);object(r);
 const art={bg,fg:knife(c,30,true)};
 if(cache.size>=3)cache.delete(cache.keys().next().value);cache.set(i,art);c=target;return art
}
function draw(i,p,t,lens){
 const r=design.rows[i],k=r.subject,q=smooth(p),{bg,fg}=assets(i,r);
 const z=lens?1.045+(lens.z-1)*.92:1.08+(r.camera==='push'?q:r.camera==='pull'?1-q:0)*.17;
 const horiz=lens?lens.x*W:r.camera==='pan'?(.5-q)*.132*W:r.camera==='drift'?(q-.5)*W*.087:0,vert=lens?lens.y*H:r.camera==='tilt'?(q-.5)*.131*H:0;
 const bob=Math.sin(t*pi),voyage=['boat','bird'].includes(k);
 c.save();c.translate(W/2+horiz*.4,H/2+vert*.4);c.scale(z,z);c.drawImage(bg,-W/2,-H/2,W,H);c.restore();
 seed=455+i;
 let x=W*.5+horiz+(voyage?(q-.5)*W*.47:0),y=H*.435+vert+(voyage?bob*11:0);
 const tall=['beam','lighthouse','clock','lens','lantern'].includes(k);
 let magnify=(wide?(tall?.79:.91):1.29)*z;
 const base={skyline:87,harbor:87,street:195,boat:103,cabin:154,bridge:100,lighthouse:197,beam:197,mountain:150,snow:150,rocks:132,waves:60}[k];
 if(base)y=H*(.5+.11*z)+vert*.4-base*magnify+(k==='boat'?bob*8:0);
 if(['sun','dawn','moon'].includes(k)){x+=W*(q-.5)*.21;y+=Math.cos(p*pi)*H*.094}
 // As the observer recedes, shrink the landmark and occlude its base first.
 const offshore=lens&&(k==='beam'||k==='lighthouse')&&/horizon|disappear|vanish/i.test(shots[i].narration);
 if(offshore){
  const away=smooth((p-.12)/.84);
  magnify*=1-.5*away;
  const water=H*.609;
  y=water+((k==='beam'?430:250)*away-197)*magnify;
  c.save();c.beginPath();c.rect(0,0,W,water);c.clip();
 }
 if(k==='beam'||k==='lighthouse'){
  const a=y-157*magnify,delta=Math.cos(t*pi*.5);
  c.globalAlpha=.32;path('gold',x,a,x+W*delta,a-144,x+W*delta,a+105);c.globalAlpha=1
 }
 if(offshore)c.restore();
 if(['boat','harbor','rocks','lighthouse','beam','waves','bridge','shore'].includes(k)){
  for(let j=0;j<62;j++){
   const xx=roll()*W+Math.sin(t*2+j)*26,yy=H*(.62+roll()*.13);
   rect(j%4?'blue':'aqua',xx,yy,15+roll()*72,2+roll()*4)
  }
 }
 if(k==='stars'||k==='galaxy'||k==='constellation'){
  for(let j=0;j<17;j++)star(roll()*W,(.12+roll()*.56)*H,4+5*(1+Math.sin(j+t*3)),'cream')
 }
 if(k==='skyline'||k==='street'){
  for(let j=0;j<29;j++){
   const xx=roll()*W,yy=H*.62+roll()*150;
   rect('gold',xx,yy,9+roll()*24,3)
  }
 }
 const turn=k==='earth'||k==='orbit'?(q-.5)*.63:voyage?.046*bob:k==='galaxy'?.18*q:0;
 if(offshore){c.save();c.beginPath();c.rect(0,0,W,H*.609);c.clip()}
 place(x,y,magnify,turn,()=>{
  c.drawImage(fg,-300,-300);
  if(k==='window'&&r.tone==='amber'){
   for(let j=0;j<12;j++)for(const d of [-1,1]){
    rect(j%2?'ink':'shadow',d*(164-j*14*q)-9,-206,18,406)
   }
  }
  if(k==='boat'&&r.habitat==='hills'){
   place(-238,-90,.64,0,()=>{
    disk('ink',0,0,111);
    for(let j=1;j<=3;j++){c.beginPath();c.arc(0,0,34*j,0,tau);c.strokeStyle=P.aqua;c.lineWidth=2;c.stroke()}
    line('aqua',5,0,0,101*Math.cos(t*pi),101*Math.sin(t*pi));disk('gold',-43,19,8)
   })
  }
  if(k==='clock')place(0,0,1,q*pi*.21,()=>line('ink',9,0,0,0,-148));
  if(k==='lens'||k==='lantern'){c.globalAlpha=.18+.55*smooth(Math.sin(t*pi));disk('cream',0,k==='lens'?0:76,39);c.globalAlpha=1}
  if(k==='chart')disk('cream',-209+385*q,108-218*q,9)
 });
 if(offshore)c.restore();
 if(k==='skyline'&&r.tone==='midnight'){
  c.fillStyle='#080c20';c.globalAlpha=.84*q;c.fillRect(0,0,W,H);c.globalAlpha=1;
  for(let j=0;j<50;j++)disk('cream',roll()*W,roll()*H*.36,q*2.4)
 }
 if(k==='fog'||k==='snow'||k==='clouds'){
  for(let j=0;j<95;j++){
   const xx=(roll()*W+65*t)%W,yy=(roll()*H+85*t)%(H*.8);
   c.globalAlpha=.48;
   if(k==='snow')disk('cream',xx,yy,1+roll()*4);
   else rect('slate',xx,yy,32+roll()*129,3+roll()*11)
  }c.globalAlpha=1
 }
 c.textAlign='center';c.textBaseline='middle';
 c.save();c.beginPath();
 for(let j=0;j<16;j++)c.rect(W*.06,H*.09-52+j*7,W*.89*smooth((t-j*.009)/.69),8);
 c.clip();c.fillStyle=P.cream;c.font='italic '+(wide?56:68)+'px "Liberation Serif",serif';
 c.fillText(r.title,W*.5,H*.09,W*.84);c.restore();
 if(r.caption){
  const size=wide?43:51;c.font=size+'px "Liberation Serif",serif';
  const words=r.caption.split(' ');let lines=[r.caption];
  if(c.measureText(r.caption).width>W*.86){
   let best=Infinity;for(let j=1;j<words.length;j++){
    const a=words.slice(0,j).join(' '),b=words.slice(j).join(' '),delta=Math.abs(a.length-b.length);
    if(delta<best){lines=[a,b];best=delta}
   }
  }
  c.fillStyle=P.cream;c.shadowColor='#07091e';c.shadowBlur=7;
  lines.forEach((v,j)=>c.fillText(v,W*.5,H*.872+(j-(lines.length-1)/2)*size*1.23,W*.86));
  c.shadowBlur=0
  c.markSpeech?.(lines,W*.5,H*.872,size*1.23,W*.86,'#ffd076',size*.25)
 }
}
return (ctx,i,p,t,shot,beat)=>{c=ctx;c.scale(S,S);draw(i,p,t,beat?.lens)}
