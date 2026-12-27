// Street journal. The dry page, the pen paths and the pigment have independent clocks.
const S=Math.min(w,h)/1000,W=w/S,H=h/S,wide=W>H,pi=Math.PI,tau=pi*2;
const P={ink:'#472f26',shadow:'#80798e',slate:'#939fa4',blue:'#70a4be',aqua:'#69afa4',gold:'#e1b65f',red:'#c74731',cream:'#f3d69e',leaf:'#85a044',pine:'#425e38',paper:'#fbf4df'};
const clamp=x=>Math.min(1,Math.max(0,x)),ease=x=>clamp(x)**2*(3-2*clamp(x));
let pigment=1,seed=871,c,sw=1.9,p,age,beat;
const random=()=> (seed=seed*16807%2147483647)/2147483647;
function canvas(a,b){const el=document.createElement('canvas');el.width=Math.ceil(a);el.height=Math.ceil(b);return el.getContext('2d')}
const paper=canvas(w,h),grain=canvas(360,360);
paper.fillStyle=P.paper;paper.fillRect(0,0,w,h);
for(const n of [18,75,360]){
 const o=canvas(n,n),d=o.createImageData(n,n);
 for(let j=0;j<d.data.length;j+=4){
  const g=random()*245;d.data[j]=g;d.data[j+1]=g;d.data[j+2]=g;d.data[j+3]=n===360?31:12
 }
 o.putImageData(d,0,0);(n===360?grain:paper).drawImage(o.canvas,0,0,n===360?360:w,n===360?360:h)
}
const tooth=grain.createPattern(grain.canvas,'repeat');
function local(x,y,z,angle,fn){c.save();c.translate(x,y);c.rotate(angle);c.scale(z,z);fn();c.restore()}
function stroke(points,d=sw,col=P.ink){
 c.beginPath();c.strokeStyle=col;c.lineWidth=d;c.lineCap='round';
 for(let j=2;j<points.length;j+=2){
  const x=points[j-2],y=points[j-1],dx=points[j]-x,dy=points[j+1]-y,L=Math.hypot(dx,dy)||1;
  const n=Math.max(2,Math.ceil(L/14)),gap=L>90&&random()<.4?Math.floor(n*.61):-1;
  const over=Math.min(5,L*.054)*random();
  c.moveTo(x-dx*over/L,y-dy*over/L);
  for(let i=1;i<=n;i++){
   const t=i/n+(i===n?over/L:0),X=x+dx*t+(random()-.5)*1.7,Y=y+dy*t+(random()-.5)*1.7;
   if(i===gap)c.moveTo(X,Y);else c.lineTo(X,Y)
  }
 }
 c.stroke()
}
function contour(a,jitter=0){
 c.beginPath();
 for(let i=0;i<a.length;i+=2)c.lineTo(a[i]+(random()-.5)*jitter,a[i+1]+(random()-.5)*jitter);
 c.closePath()
}
function wash(a,col,alpha=.54,rough=6){
 c.save();c.translate(1.8,-1.7);c.globalCompositeOperation='multiply';c.fillStyle=P[col];c.strokeStyle=P[col];
 for(let i=0;i<3;i++){
  contour(a,rough);c.globalAlpha=alpha*.42*pigment;c.fill();
  if(!i){c.globalAlpha=alpha*.6*pigment;c.lineWidth=2.8;c.stroke()}
 }
 c.restore()
}
function shape(a,col,alpha=.66){
 contour(a);c.fillStyle=P.paper;c.fill();stroke(a.concat(a.slice(0,2)));
 if(col)wash(a,col,alpha)
}
function box(x,y,a,b,k,o){shape([x,y,x+a,y,x+a,y+b,x,y+b],k,o)}
function ellipse(x,y,a,b=a){return Array.from({length:22},(_,j)=>[x+a*Math.cos(j*tau/22),y+b*Math.sin(j*tau/22)]).flat()}
function oval(x,y,a,b,k,o){shape(ellipse(x,y,a,b),k,o)}
function mark(x,y,a,b,k,o=.6){c.save();c.globalAlpha=o*pigment;c.fillStyle=P[k];c.beginPath();c.ellipse(x,y,a,b,random()*.6-.3,0,tau);c.fill();c.restore()}
function hatch(x,y,a,b,n){for(let i=0;i<n;i++)stroke([x+i*a/n,y,x+i*a/n-7,y+b],.86)}
function tree(x,y,z){
 local(x,y,z,0,()=>{
  shape([-11,0,-4,-148,-43,-224,1,-173,33,-245,10,-157,14,0],'cream');
  stroke([2,-4,4,-133,43,-186]);stroke([-2,-39,-6,-113,-58,-175]);
  for(let j=0;j<6;j++){
   const a=(j%3-1)*73+random()*18,b=-221-Math.floor(j/3)*72-34*(j%3===1);
   wash(ellipse(a,b,86,77),'leaf',.51,34);
   wash(ellipse(a+24,b+24,57,39),'pine',.44,29);
   for(let k=0;k<49;k++){
    const t=random()*tau,r=random()*89;
    mark(a+r*Math.sin(t),b+r*Math.cos(t),2+random()*9,2+random()*6,k%6===0?'paper':r>52?'leaf':'pine',.24+random()*.41)
   }
   for(let k=0;k<9;k++){
    const t=random()*tau,u=a+82*Math.cos(t),v=b+69*Math.sin(t);
    stroke([u-8,v+6,u-4,v-5,u,v,u+7,v-3,u+11,v+3],1.25)
   }
  }
 })
}
function facade(x,y,a,b,k,near){
 const left=x+a*.78,depth=a*.22;
 box(x,y-b,a*.78,b,k,.49);
 shape([left,y-b,x+a,y-b+depth*.43,x+a,y,left,y],'shadow',.48);
 stroke([x-6,y-b+10,left,y-b+10,x+a+7,y-b+depth*.43+9]);
 if(near){
  shape([x-7,y-b,left+6,y-b,left-a*.17,y-b-36,x+12,y-b-36],'red',.36);
  box(x+a*.19,y-b-58,a*.1,24,'cream');
  box(x+a*.1,y-71,a*.21,71,'shadow');
  stroke([x+a*.2,y-69,x+a*.2,y])
 }
 for(let j=26;j<b-(near?89:12);j+=48){
  stroke([x-3,y-b+j+28,left+3,y-b+j+26],.8);
  for(let i=12;i<a*.78-17;i+=33){
   if(random()<.12)continue;
   const yy=y-b+j;
   stroke([x+i,yy+20,x+i,yy,x+i+15,yy,x+i+15,yy+20],1.15);
   if(random()<.65)wash([x+i,yy,x+i+14,yy,x+i+13,yy+19,x+i,yy+20],'slate',.56,2);
   stroke([x+i-4,yy+20,x+i+19,yy+20],1.3)
  }
 }
 hatch(left+10,y-65,depth*.72,57,7)
}
function backdrop(r){
 const base=H*.564,park=r.habitat==='park',canal=r.habitat==='canal',old=r.habitat==='oldtown';
 const sky={morning:'blue',noon:'aqua',sunset:'gold',rain:'slate',evening:'shadow'}[r.tone];
 for(let n=0;n<6;n++)wash(ellipse(random()*W,base-H*(.19+random()*.12),W*.33,H*.116),sky,.15,69);
 if(r.tone==='sunset')wash(ellipse(.69*W,base-376,76,76),'red',.61);
 sw=1.04;
 for(let x=-150;x<W+86;){
  const a=68+random()*106,b=90+random()*(old?129:323);
  facade(x,base,a,b,random()<.4?'slate':'cream',false);x+=a*.95
 }
 sw=1.65;
 if(r.habitat==='square'||old||r.habitat==='depot'){
  for(const x of [W*.055,W*.713])facade(x,base+40,W*.27,old?348:280,old?'gold':'cream',true)
 }
 if(park||canal){
  for(let j=0;j<9;j++)tree(random()*W,base+5,.35+random()*.36)
 }
 wash([-130,base,W+130,base,W+130,H*.82,-130,H*.82],park?'leaf':canal?'blue':'cream',.45,16);
 stroke([-60,base,W+90,base],1.5);
 if(canal){
  for(let j=0;j<100;j++){
   const a=random()*W,b=base+random()*H*.19;
   stroke([a,b,a+31+random()*70,b-3],1.5,j%3?P.blue:P.paper)
  }
 }else if(park){
  wash([W*.33,base,W*.39,base,W*.88,H*.79,W*.51,H*.79],'gold',.41);
  for(let j=0;j<270;j++)mark(random()*W,base+random()*H*.19,2+random()*3,2,'pine',.42)
 }else{
  for(let j=-4;j<=4;j++)stroke([W*.5+j*53,base,W*.5+j*285,H*.83],1.05);
  for(let j=0;j<6;j++)stroke([0,base+j*j*11,W,base+j*j*11],.8)
 }
 if(r.habitat==='depot'||r.habitat==='avenue'){
  for(const y of [base-285,base-247])stroke([-60,y,W*.55,y+41,W+60,y-21]);
  for(const x of [W*.13,W*.85])stroke([x,base+20,x,base-294,x+55,base-284],3)
 }
 if(!canal){tree(W*.09,base+71,park?1.13:.73);tree(W*.91,base+44,old?.54:.94)}
}
function limb(x,y,x2,y2,d,k){
 const L=Math.hypot(x2-x,y2-y);
 local(x,y,1,Math.atan2(y2-y,x2-x),()=>shape([0,-d,L,-d*.65,L+2,d*.6,0,d],k))
}
function person(x,y,z,t,color='red',still=false){
 local(x,y,z,0,()=>{
  const gait=still?0:Math.sin(t*pi/.5),lift=still?0:Math.abs(gait)*4;
  for(const d of [-1,1]){
   const knee=9+gait*d*17,foot=d*gait*37;
   limb(0,-90+lift,knee,-47,8,'shadow');limb(knee,-47,foot,-8+lift,6,'slate');oval(foot+4,-5+lift,10,4,'ink')
  }
  shape([-14,-149+lift,12,-155+lift,22,-91+lift,-19,-87+lift],color,.82);
  limb(5,-143+lift,-7*gait,-113+lift,7,color);limb(-7*gait,-113+lift,17-25*gait,-98+lift,5,'cream');
  oval(1,-171+lift,14,19,'cream');shape([-13,-163+lift,-18,-184+lift,-8,-194+lift,10,-192+lift,15,-181+lift,0,-181+lift,-5,-167+lift],'ink',.88);
  stroke([15,-175+lift,19,-169+lift,14,-168+lift])
 })
}
function wheel(x,y,d){
 oval(x,y,d,d,'slate',.12);oval(x,y,5,5,'ink');
 for(let j=0;j<11;j++)stroke([x,y,x+d*Math.cos(tau*j/11+age),y+d*Math.sin(tau*j/11+age)],1)
}
function bike(rider){
 wheel(-99,-66,65);wheel(99,-66,65);
 stroke([-99,-66,-45,-151,2,-66,-99,-66,-45,-151,66,-151,2,-66,66,-151,99,-66],5);
 stroke([-46,-150,-56,-177,-77,-177,-39,-177],5);stroke([69,-147,59,-185,92,-185],4);
 if(rider){
  const f=Math.sin(age*tau);
  limb(-55,-178,8,-144,13,'shadow');limb(8,-144,5+f*18,-71+19*Math.cos(age*tau),10,'slate');
  shape([-68,-182,-47,-261,-17,-267,6,-252,-30,-166],'red',.85);
  limb(-14,-247,16,-207,10,'red');limb(16,-207,81,-186,7,'cream');
  oval(-7,-286,20,25,'cream');shape([-31,-287,-23,-309,1,-317,22,-294,-2,-297],'blue')
 }
}
function vehicle(k){
 if(k==='car'){
  shape([-208,-44,-196,-117,-111,-135,-59,-202,70,-205,145,-126,209,-112,222,-44],'blue');
  shape([-96,-135,-51,-192,3,-192,3,-135],null);shape([16,-192,62,-192,125,-134,16,-134],null);
  stroke([6,-133,5,-54]);oval(193,-95,13,8,'gold');
 }else{
  if(k==='tram'){stroke([-34,-253,21,-314,-37,-364,78,-364],4);stroke([-410,-369,439,-369])}
  box(-222,-247,445,201,k==='tram'?'red':'gold',.77);box(-230,-257,460,15,'shadow');
  box(-221,-229,443,109,'cream');
  for(let i=-205;i<172;i+=60){box(i,-212,50,77,'blue',.37);stroke([i,-188,i+48,-188])}
  box(145,-214,55,160,'shadow');stroke([171,-214,171,-54]);box(-220,-99,364,9,'cream');
  oval(-186,-75,9,9,'gold');stroke([-232,-38,229,-38],4)
 }
 for(const x of [-139,139]){oval(x,-42,39,39,'ink',.91);oval(x,-42,20,20,'slate')}
}
function envelope(x,y,z,a=0){
 local(x,y,z,a,()=>{
  box(-176,-104,352,208,'cream',.25);
  stroke([-176,101,-28,-17,25,-17,176,102]);
  shape([-176,-104,176,-104,0,31],'cream',.42);oval(0,24,19,19,'red',1)
 })
}
function storefront(k){
 box(-192,-313,384,313,'cream',.52);
 box(-167,-198,220,149,'blue',.35);box(73,-211,91,211,'shadow',.55);
 for(let i=0;i<8;i++)shape([-192+48*i,-288,-144+48*i,-288,-134+48*i,-217,-182+48*i,-217],i%2?'paper':'red');
 for(let i=0;i<6;i++){
  const x=i*34-142;
  if(k==='bakery'){oval(x,-84,13,32,'gold');hatch(x-8,-99,23,15,4)}
  if(k==='market'){for(let j=0;j<3;j++)oval(x,-69-25*j,14,14,j%2?'leaf':'red')}
 }
 if(k==='cafe'){
  box(-109,-94,15,89,'ink');oval(-102,-96,88,16,'slate');
  oval(-77,-122,15,11,'cream');box(-125,-146,38,36,null);
  stroke([-110,-150,-104,-163,-115,-176,-108,-186])
 }
}
function arch(k){
 const tunnel=k==='tunnel';
 box(-239,-292,478,261,'cream');
 const pts=[-165,0];
 for(let i=0;i<=24;i++)pts.push(-165*Math.cos(pi*i/24),-57-169*Math.sin(pi*i/24));
 for(let y=-267;y<-32;y+=27){
  stroke([-236,y,236,y],1.1,P.shadow);
  for(let x=-219+(y%2?29:0);x<232;x+=53)stroke([x,y,x,y+26],1,P.shadow)
 }
 shape([...pts,165,0],tunnel?'ink':'slate',tunnel?.93:.44);
 if(tunnel){
  for(let j=1;j<6;j++)local(0,-34*j,1-j*.155,0,()=>stroke(pts,2,P.cream))
 }else{
  stroke([-240,-290,-240,-333,240,-333,240,-292]);
  for(let j=0;j<=16;j++)stroke([-240+j*30,-330,-240+j*30,-293])
 }
 if(k==='gate'){for(let j=-6;j<=6;j++)stroke([j*22,0,j*22,-160],4);return}
 for(let i=0;i<22;i++){
  const y=-31+i*4,x=(i*97+age*80)%436-231;
  stroke([x,y,x+37,y+2,x+76,y-2],3,P.blue)
 }
}
function subject(r){
 const k=r.subject;
 switch(k){
 case 'custom':for(const [col,...v] of r.drawing)shape(v.map((n,i)=>(n-50)*4.5-(i%2?198:0)),col);break;
 case 'tram':case 'bus':case 'car':vehicle(k);break;
 case 'bicycle':case 'cyclist':bike(k==='cyclist');break;
 case 'walker':case 'courier':case 'crossing':case 'couple':case 'crowd':
  if(k==='crossing')for(let j=-3;j<=3;j++)shape([j*74,-48,j*74+41,-48,j*74+15,18,j*74-26,18],null);
  if(k==='crowd')for(let i=0;i<7;i++)person(i*68-205,-42+(i%2)*13,1.24,age+i*.36,i%2?'gold':'blue');
  if(k==='couple')person(-81,0,1.83,age+.16,'blue');
  person(k==='couple'?54:0,0,1.91,age);
  if(k==='courier')envelope(54,-185,.38,.09);break;
 case 'letter':envelope(0,-183,1.26,-.13+.06*Math.sin(age*2));break;
 case 'postbox':box(-70,-301,140,301,'red',.9);box(-85,-316,170,22,'ink');box(-53,-259,106,19,'ink');box(-41,-206,82,77,null);hatch(-29,-193,57,17,6);
  local(0,0,1,0,()=>{c.beginPath();c.rect(-88,-410,176,162);c.clip();envelope(0,-330+155*ease(p),.3)});break;
 case 'market':case 'bakery':case 'cafe':storefront(k);break;
 case 'clock':oval(0,-182,163,163,'cream',.39);
  for(let j=0;j<12;j++)local(0,-182,1,j*pi/6,()=>stroke([0,-146,0,-125],4));
  local(0,-182,1,Math.min(0,p-.5),()=>stroke([0,17,0,-118],6));stroke([0,-182,-70,-142],8);break;
 case 'tree':tree(0,0,1.1);break;
 case 'bench':
  for(const x of [-165,165]){stroke([x,0,x,-200],9);stroke([x,-84,x+29,0],6)}
  for(let j=0;j<3;j++)box(-202,-195+j*34,404,27,'gold');
  box(-210,-88,420,23,'cream');if(r.habitat==='depot')envelope(4,-115,.32,-.18);break;
 case 'bridge':case 'tunnel':case 'gate':arch(k);break;
 case 'boat':shape([-241,-91,225,-91,144,-8,-152,-8],'red');stroke([0,-90,0,-376],5);shape([-12,-345,-178,-110,-12,-110],'cream');shape([13,-306,177,-110,13,-110],'gold');break;
 case 'river':{
  const channel=u=>[63*Math.sin(6*u),31+161*u,-127+212*u];
  const left=[],right=[];
  for(let j=0;j<=30;j++){
   const [x,a,y]=channel(j/30);
   left.push(x-a,y);right.unshift(x+a,y)
  }
  wash([-328,-137,...left,-330,85],'leaf',.76,13);
  wash([328,85,...right,330,-137],'pine',.61,16);
  shape([...left,...right],'aqua',.59);
  for(let j=0;j<57;j++){
   const [x,a,y]=channel((j/57+age*.23)%1),z=x+a*(Math.sin(j*43)*.81-.12);
   stroke([z,y,z+a*.13,y+2,z+a*.26,y-1],2.6,j%3?P.paper:P.blue)
  }
  tree(-183,-62,.64);tree(158,-104,.41);tree(244,-48,.76);
  for(let j=0;j<39;j++){
   const x=(j%2?-1:1)*(227+48*Math.sin(j)),y=30+40*Math.cos(9*j);
   stroke([x,y,x+15*Math.sin(j*13+age),y-45],2,P.pine)
  }
  break}
 case 'map':
  if(k==='map')box(-224,-376,448,357,'cream',.4);
  for(let j=0;j<12;j++){
   const pts=[];for(let n=0;n<=36;n++)pts.push(n*12-217,-174+Math.sin(n*.22+age*.17)*79+j*3);
   stroke(pts,4,j%4?P.blue:P.aqua)
  }
  if(k==='map'){for(let j=0;j<7;j++)stroke([-180+j*56,-344,-121+j*49,-40]);stroke([-194,-98,-115,-228,95,-169,161,-301],4,P.red);oval(161,-301,11,11,'red')}
  break;
 case 'grate':
  shape([-228,-205,171,-205,224,-14,-172,-14],'slate');
  for(let i=0;i<12;i++)stroke([-211+i*33,-190,-162+i*33,-32],9);
  for(let i=0;i<4;i++)oval(-100+i*62,-273+age*96%171,7,13,'blue');break;
 case 'rain':oval(0,-222,199,90,'red');box(-8,-222,16,169,'ink');stroke([0,-60,8,-17,39,-18,48,-49],9);break;
 case 'bird':{
  const v=95*Math.sin(age*5);
  shape([-34,-157,5,-219+v,88,-281+v,59,-209+v,45,-154],'slate');
  shape([-41,-147,-140,-181,-128,-157,-159,-137,-34,-129],'pine');
  oval(0,-145,85,40,'cream');oval(66,-173,37,34,'gold');
  shape([97,-182,140,-169,98,-161],'red');oval(79,-182,5,5,'ink',1);
  shape([35,-150,-32,-232+v,-141,-283+v,-122,-246+v,-135,-245+v,-97,-207+v,-109,-206+v,-62,-160,-8,-130],'blue');
  for(let j=0;j<5;j++)stroke([-111+j*11,-255+j*13+v,7-j*9,-158+j*4],2,P.slate);
  break}
 case 'flower':
  for(let i=-3;i<=3;i++){const x=i*48,y=-193+54*Math.sin(i*5);
   stroke([i*22,-36,x,y],4,P.pine);
   for(let j=0;j<6;j++)oval(x+19*Math.sin(j*tau/6),y+19*Math.cos(j*tau/6),13,14,i%2?'red':'gold')}
  box(-136,-77,272,77,'cream');break;
 case 'lamp':stroke([0,0,0,-340],12);box(-36,-42,72,42,'shadow');shape([-35,-315,-63,-438,59,-438,36,-315],'gold');shape([-70,-438,0,-489,70,-438],'ink');break;
 case 'station':case 'skyline':
  for(let j=0;j<3;j++)facade(-221+j*151,0,152,235+(j===1?135:0),j%2?'cream':'gold',true);
  if(k==='station'){oval(-12,-288,47,47,'paper');stroke([-12,-321,-12,-288,19,-281],4)}
  break;
 case 'window':box(-162,-392,324,392,'cream');
  for(let x of [-144,8])for(let y of [-374,-189])box(x,y,135,167,'blue',.43);
  if(r.tone==='evening')envelope(0,-79,.53);break;
 case 'fountain':
  oval(0,-49,217,48,'aqua');box(-19,-222,38,159,'slate');oval(0,-210,101,31,'blue');
  for(let j=-2;j<=2;j++){const q=[];for(let i=0;i<=20;i++)q.push(i*4*j,-217-144*Math.sin(i*.16)+6*i);stroke(q,3,P.blue)}break;
 case 'violin':
  person(0,0,1.87,age,'blue',true);oval(47,-248,49,28,'gold');oval(107,-252,32,24,'gold');stroke([72,-252,193,-271],9);
  local(79,-248+Math.sin(age*4)*26,1,.42,()=>stroke([0,-101,0,116],4));break
 }
}
const plates=new Map();
function page(index,r){
 if(plates.has(index))return plates.get(index);
 const target=c;
 function bake(level){
  seed=3847+index*2497;sw=1.4;pigment=level;c=canvas(w,h);c.scale(S,S);backdrop(r);
  return c.canvas
 }
 const layers=[bake(0),bake(1)];c=target;
 if(plates.size>=3)plates.delete(plates.keys().next().value);
 plates.set(index,layers);return layers
}
function handwriting(text,x,y,size,max,amount,center=false){
 c.save();c.font=size+'px "Patrick Hand",cursive';c.fillStyle=P.ink;
 const span=Math.min(max,c.measureText(text).width);
 const left=center?x-span/2:x;
 c.beginPath();c.rect(left-6,y-size*1.25,(span+14)*amount,size*1.7);c.clip();
 c.fillText(text,left,y,max);c.restore()
}
function frame(i,t,beat){
 const r=design.rows[i],k=r.subject,q=ease(p),moving=['tram','boat','car','bus','courier','walker','cyclist','bird','crossing'].includes(k);
 const [lines,paint]=page(i,r);
 // Keep the framing moving through each spoken beat, including the end of a pan.
 const dolly=beat?.index>=0?(r.camera==='pull'?-1:1)*(.012+.093*p):0;
 const lens=beat?.lens;
 const z=lens?1.025+(lens.z-1)*.82:1+dolly+(r.camera==='push'?.17*q:r.camera==='pull'?.18*(1-q)+.105:.075);
 c.save();c.translate(W/2,H*.48);c.scale(z,z);
 if(lens)c.translate(W*(-.5+lens.x*.62),H*(-.48+lens.y*.62));
 else c.translate(-W*.5+(r.camera==='pan'?W*.086*(.5-q):r.camera==='follow'?W*.086*(.5-ease(p-.06)):0),-H*.48+(r.camera==='crane'?(.5-q)*H*.085:0));
 const edge=new Path2D();seed=377+i;
 for(let j=0;j<240;j++){
  const a=tau*j/240,f=.958+random()*.054;
  const x=W*(.5+.466*f*Math.sign(Math.cos(a))*Math.abs(Math.cos(a))**.43),y=H*(.47+.297*f*Math.sign(Math.sin(a))*Math.abs(Math.sin(a))**.5);
  edge.lineTo(x,y);mark(x,y,random()*11,random()*9,j%3?'blue':'leaf',.22)
 }
 edge.closePath();c.save();c.clip(edge);
 c.save();c.beginPath();c.rect(0,0,W*ease(.31+t*1.55),H);c.clip();c.drawImage(lines,0,0,W,H);c.restore();
 const boundary=W*(1.2*ease((p-.055)/.61)-.094);
 c.save();c.beginPath();c.moveTo(0,0);
 for(let j=0;j<=H+10;j+=7)c.lineTo(boundary+Math.sin(j*.023)*27+random()*24,j);
 c.lineTo(0,H);c.clip();c.drawImage(paint,0,0,W,H);c.restore();
 if(r.tone==='rain')for(let j=0;j<80;j++){
  const x=random()*W,y=(random()*H+age*313)%H;stroke([x,y,x-7,y+24],1.5,P.blue)
 }
 c.restore();
 const scale=(wide?1.15:1.52)*(k==='bird'?1.12:1);
 const x=W*(.5+(lens?.x||0)*.88+(moving?(q-.5)*(wide?.42:.245):0)),y=H*((k==='bird'?.51:.674)+(lens?.y||0)*.56)+(k==='boat'?6*Math.sin(t*3):0);
 seed=857+i*29+(['walker','courier','crowd','couple','crossing','violin','cyclist'].includes(k)?Math.floor(t*12):0);
 pigment=ease((p-.1)/.32);sw=1.77;
 local(x,y,scale,0,()=>{
  if(k==='car'&&beat&&/\bvanish(?:ed|es)?\b/i.test(shots[i].narration)){
   c.globalAlpha*=1-ease((beat.hit+.09)/.46)
  }
  if(!['bird','letter','map','custom','river'].includes(k))wash(ellipse(0,0,151,15),'shadow',.42);
  if(t<.52){c.beginPath();c.rect(-370,-550,740*ease(.22+t*1.5),684);c.clip()}
  if(beat&&k==='lamp'&&beat.hit>=0){
   const radius=150+32*Math.exp(-beat.hit*5);
   const glow=c.createRadialGradient(0,-362,0,0,-362,radius);
   glow.addColorStop(0,'#ffdc69ec');glow.addColorStop(1,'#ffc93900');
   c.fillStyle=glow;c.fillRect(-radius,-362-radius,radius*2,radius*2)
  }
  subject(r)
 });
 c.restore();
 // A windblown leaf traces the route through the street. Each spoken
 // beat carries it into the next arc, independent of the camera movement.
 if(beat&&beat.index>=0){
  const u=(beat.index+beat.phase)/shots[i].narration.split(/\s+/).length;
  const theta=(i%2?-1:1)*u*tau;
  const lx=W*(.1+.8*u),ly=H*(.696+.027*Math.sin(2*theta+i));
  local(lx,ly,wide?.76:1,theta+.4*Math.sin(theta*3),()=>{
   c.beginPath();c.moveTo(-29,0);c.bezierCurveTo(-7,-24,9,-12,30,0);
   c.bezierCurveTo(6,5,-7,26,-29,0);c.fillStyle='#bf5527';c.fill();
   c.strokeStyle=P.ink;c.lineWidth=1.8;c.stroke();
   c.beginPath();c.moveTo(-36,4);c.quadraticCurveTo(-18,-1,22,0);c.stroke()
  })
 }
 const amount=ease(t/.55);
 handwriting(r.title,W*.068,H*.103,wide?57:70,W*.86,amount);
 stroke([W*.07,H*.121,W*(.07+.172*amount),H*.118],1.8);
 if(r.caption){
  const size=wide?45:55;c.font=size+'px "Patrick Hand",cursive';
  const words=r.caption.split(' '),parts=[];
  let row='';
  for(const word of words){
   if(row&&c.measureText(row+' '+word).width>W*.855){parts.push(row);row=''}
   row+=(row?' ':'')+word
  }
  if(row)parts.push(row);
  const d=Math.min(size,H*.178/(1.16*parts.length));
  c.font=d+'px "Patrick Hand",cursive';
  c.markSpeech?.(parts,W*.5,H*.89,d*1.16,W*.88,P.red,d*.22);
  parts.forEach((v,j)=>handwriting(v,W*.5,H*.89+(j-(parts.length-1)/2)*d*1.16,d,W*.88,ease((t-j*.09)/.32),true))
 }
}
return (ctx,index,progress,t,shot,beat)=>{
 c=ctx;p=progress;age=Math.floor(t*12)/12;c.scale(S,S);
 c.drawImage(paper.canvas,0,0,W,H);frame(index,t,beat);
 c.fillStyle=tooth;c.fillRect(0,0,W,H)
}
