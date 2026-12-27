// Field notes. Coordinates on a 1000-unit short edge; all random choices are seeded per plate.
const S=Math.min(w,h)/1000,W=w/S,H=h/S,wide=w>h,pi=Math.PI,TAU=2*pi;
const C={ink:'#42362c',ochre:'#c68b3e',rust:'#c34120',jade:'#245c51',moss:'#879439',blue:'#438aa0',slate:'#51677b',paper:'#fbf2db'};
const clip=x=>Math.max(0,Math.min(1,x)),ss=x=>clip(x)**2*(3-2*clip(x));
let seed=10;
function rnd(){seed=seed*16807%2147483647;return seed/2147483647}
function surface(width,height){
 const a=document.createElement('canvas');a.width=width;a.height=height;return a.getContext('2d')
}
const sheet=surface(w,h);
sheet.fillStyle=C.paper;sheet.fillRect(0,0,w,h);
for(const n of [16,67,234,Math.max(w,h)]){
 const g=surface(n,n),d=g.createImageData(n,n);
 for(let i=0;i<d.data.length;i+=4){
  d.data[i]=d.data[i+1]=d.data[i+2]=rnd()*255;d.data[i+3]=n>300?27:11
 }
 g.putImageData(d,0,0);sheet.drawImage(g.canvas,0,0,w,h)
}
for(let i=0;i<4700;i++){
 const x=rnd()*w,y=rnd()*h;
 sheet.strokeStyle=i%2?'#77502b15':'#fff9dd59';
 sheet.beginPath();sheet.moveTo(x,y);sheet.quadraticCurveTo(x+3,y+2,x+10*rnd(),y+rnd()*5);sheet.stroke()
}
const vignette=sheet.createRadialGradient(w/2,h/2,0,w/2,h/2,Math.hypot(w,h)/2);
vignette.addColorStop(.42,'#6f412000');vignette.addColorStop(1,'#6f412022');sheet.fillStyle=vignette;sheet.fillRect(0,0,w,h);
let strokes;
function brush(col,x,y,X,Y,width,opacity=.67,bend=0,mode='leaf'){
 const dx=X-x,dy=Y-y,L=Math.hypot(dx,dy)||1,n=Math.min(60,Math.max(8,Math.ceil(L/6)));
 const pts=[];
 for(let i=0;i<=n;i++){
  const p=i/n,u=Math.sin(pi*p),a=mode==='leaf'?u**.77:mode==='tip'?1-p*.96:mode==='even'?1:.34+.66*Math.sqrt(u);
  const r=width*.5*a*(.8+.4*rnd());
  pts.push([x+dx*p-dy/L*bend*u,y+dy*p+dx/L*bend*u,-dy/L*r,dx/L*r])
 }
 const hairs=Array.from({length:width>5?6:3},()=>[rnd()*2.1-1.05,1+rnd()*7,1+rnd()*4,.63+rnd()*.37]);
 strokes.push((c,f)=>{
  const end=Math.ceil(n*f),path=new Path2D();
  function edge(q,b,k){const [xx,yy,rx,ry]=pts[b];q.lineTo(xx+rx*k,yy+ry*k)}
  for(let j=0;j<=end;j++)edge(path,j,1);
  for(let j=end;j>=0;j--)edge(path,j,-1);
  c.fillStyle=c.strokeStyle=C[col];c.globalAlpha=opacity*.61;c.fill(path);
  c.lineWidth=Math.max(.55,width*.046);
  for(const [k,d,g,l] of hairs){
   c.beginPath();for(let j=0;j<=Math.min(end,n*l);j++)edge(c,j,k);
   c.setLineDash([d,g]);c.globalAlpha=opacity*(.43+Math.abs(k)*.38);c.stroke()
  }
  c.setLineDash([]);c.globalAlpha=1
 })
}
function wash(col,pts,alpha=.44,jitter=4){
 const paths=[];
 for(let j=0;j<3;j++){
  const q=new Path2D();for(const [x,y] of pts)q.lineTo(x+(rnd()-.5)*jitter,y+(rnd()-.5)*jitter);
  q.closePath();paths.push(q)
 }
 strokes.push((c,f)=>{c.fillStyle=C[col];c.globalAlpha=alpha*f/3;for(const q of paths)c.fill(q);c.globalAlpha=1})
}
function dab(k,x,y,a,b,o=.58){
 wash(k,Array.from({length:24},(_,i)=>[x+a*Math.cos(i*TAU/24),y+b*Math.sin(i*TAU/24)]),o,Math.min(a,b)*.18)
}
function cluster(x,y,r,k,n=22){
 for(let i=0;i<n;i++){
  const t=rnd()*TAU,d=rnd()*r,a=x+d*Math.cos(t),b=y+.64*d*Math.sin(t);
  brush(k,a,b,a+r*(rnd()-.35),b-r*(.14+rnd()*.32),r*(.12+rnd()*.26),.35+rnd()*.58)
 }
}
function tree(x,y,s,conifer=false,roots=false){
 const b=brush;
 if(roots)for(let j=-3;j<=3;j++)b('ink',x,y-70*s,x+j*46*s,y+58*s,11*s,.79,-j*8*s,'tip');
 b('ink',x,y,x-5*s,y-344*s,19*s,.85,4*s,'tip');
 if(conifer){
  for(let i=0;i<21;i++){
   for(const sign of [-1,1]){
    const a=x+sign*(25+i*4)*s,bottom=y+(-346+13*i)*s;
    b('jade',x-3*s,bottom,a,bottom+s*(31+14*rnd()),(12+i)*s,.82,sign*7*s);
    b('slate',x-4*s,bottom,a+sign*13*s,bottom+s*51,13*s,.47)
   }
  }
 }else{
  for(let i=0;i<9;i++){
   const u=(i-4)*37*s,v=y-(265+93*Math.cos(i*.8-3.2)+rnd()*55)*s;
   b('ink',x,y-(110+rnd()*75)*s,x+u,v,8*s,.8,22*s,'tip');
   dab('moss',x+u,v,64*s,42*s,.34);cluster(x+u,v,62*s,i%2?'jade':'moss',15)
  }
 }
}
function butterfly(x,y,s){
 for(const d of [-1,1]){
  const a=d*s;
  for(const lower of [true,false]){
   const pts=lower?[[0,0],[108,-13],[129,60],[105,111],[70,124],[27,91]]:[[0,12],[30,-78],[106,-157],[183,-179],[178,-97],[137,-15],[81,17]];
   wash('ink',pts.map(([u,v])=>[x+u*a,y+v*s]),.99);
   const inner=pts.map(([u,v])=>[x+(.78*u+8)*a,y+.82*v*s]);
   wash('rust',inner,.99);wash('ochre',inner,.58);
   for(const [u,v] of inner)brush('ink',x,y,x+(u-x)*.98,y+(v-y)*.95,4*s,.9,3*s,'tip');
   for(let j=0;j<8;j++){
    const u=lower?108+12*Math.sin(j*.45):165-4*j,v=lower?11+j*10:-148+j*17;
    dab('paper',x+u*a,y+v*s,3*s,4*s,.96)
   }
  }
  brush('ink',x,y-32*s,x+29*a,y-80*s,2.6*s,.98,4*s)
 }
 brush('ink',x,y-52*s,x,y+91*s,17*s,1,0,'brush')
}
function flower(x,y,s,k='rust'){
 brush('jade',x,y+195*s,x,y,5*s,.8,-17*s,'tip');
 for(let i=0;i<4;i++)brush('moss',x+12*s,y+(160-i*27)*s,x+(i%2?90:-74)*s,y+(115-i*25)*s,27*s,.78,13*s);
 for(let i=0;i<9;i++)brush(k,x,y,x+63*s*Math.sin(i*.7),y+52*s*Math.cos(i*.7),37*s,.75,9*s);
 dab('ochre',x,y,14*s,12*s,.97)
}
function peak(x,y,s,ice){
 const P=[[x-274*s,y],[x-130*s,y-135*s],[x-89*s,y-118*s],[x-15*s,y-268*s],[x+63*s,y-164*s],[x+98*s,y-179*s],[x+278*s,y]];
 wash('slate',P,.64,12);wash('paper',[P[1],P[2],P[3],[x,y-105*s],[x-44*s,y-60*s]],.97);
 if(ice){
  wash('blue',[[x-142*s,y-116*s],[x+10*s,y-155*s],[x+117*s,y-72*s],[x+178*s,y+112*s],[x-143*s,y+103*s]],.63);
  for(let i=0;i<24;i++){
   const u=x+(rnd()-.5)*230*s;
   brush(i%3?'paper':'blue',u,y-90*s,u+rnd()*80*s,y+110*s,s*(4+rnd()*26),.72,16*s)
  }
 }
}
function stones(y,count){
 for(let i=0;i<count;i++){
  const x=(rnd()-.5)*477,b=y+rnd()*74,r=14+rnd()*45;
  wash(i%3?'slate':'ochre',[[x-r,b],[x-r*.64,b-r*.63],[x+r*.4,b-r*.78],[x+r,b],[x,b+r*.22]],.65);
  brush('ink',x,b+7,x+r,b-6,9,.52)
 }
}
function subject(r){
 const k=r.subject,b=brush;
 if(k==='custom'){for(const [col,x,y,X,Y,d,o] of r.drawing)b(col,(x-50)*4.7,(y-50)*4.7,(X-50)*4.7,(Y-50)*4.7,d*4.7,o,0,'brush');return}
 switch(k){
 case 'monarch':butterfly(0,0,1.24);break;
 case 'migration':for(let i=0;i<7;i++)butterfly(i*65-191,126-i*42+35*Math.sin(4*i),.17+i*.034);break;
 case 'compass':dab('rust',-130,-132,56,56,.93);for(let i=0;i<24;i++)b('ink',Math.cos(i*pi/12)*125,41+Math.sin(i*pi/12)*125,Math.cos(i*pi/12)*140,41+Math.sin(i*pi/12)*140,3,.9);
 wash('rust',[[-20,58],[90,-108],[20,42]],.97);wash('slate',[[-20,58],[-90,190],[20,42]],.91);break;
 case 'cloud':case 'rain':case 'storm':
 for(let j=0;j<8;j++)dab(k==='storm'?'slate':'blue',j*55-190,-92-Math.sin(j*.45)*60,86,48,.41);
 if(k!=='cloud')for(let j=0;j<63;j++){const x=rnd()*450-210,y=rnd()*160-83;b('blue',x,y,x-32,y+96,3,.72)}
 if(k==='storm')tree(62,175,.6,false,true);break;
 case 'spruce':case 'forest':case 'roost':case 'canopy':
 if(k!=='spruce')for(let i=-3;i<=3;i++)tree(i*75,132,.48+rnd()*.45,true);
 tree(0,186,1.18,true);if(k==='roost')for(let i=0;i<16;i++)butterfly((rnd()-.5)*151,rnd()*182-65,.093);break;
 case 'larva':case 'milkweed':case 'chrysalis':
 b('jade',-161,170,-66,-208,12,.94,51,'tip');
 for(let j=0;j<5;j++)b(j%2?'jade':'moss',-80,-128+j*56,j%2?-229:162,-185+j*63,65,.75,17);
 if(k==='larva')for(let j=0;j<15;j++){dab('ink',-60+j*14,-67-18*Math.sin(j*.24),15,21,.9);b(j%2?'paper':'ochre',-60+j*14,-88-18*Math.sin(j*.24),-60+j*14,-50-18*Math.sin(j*.24),7,.95)}
 if(k==='chrysalis'){b('ink',110,-134,110,-94,6);b('jade',110,-96,110,100,86,.95,5,'brush');b('moss',115,-88,115,78,65,.86);b('ochre',74,-56,149,-54,7,.98)}
 if(k==='milkweed')cluster(-58,-173,67,'rust',52);break;
 case 'blossom':case 'fireweed':case 'meadow':
 for(let i=-3;i<=3;i++)flower(65*i,-68+Math.sin(i*4)*50,i===0?1.16:.5+rnd()*.42,i%3?'ochre':'rust');
 if(k==='blossom')butterfly(-36,-144,.43);break;
 case 'alder':tree(0,195,1.04);break;
 case 'mangrove':tree(0,142,.93,false,true);break;
 case 'roots':case 'fish':case 'mud':
 for(let j=-1;j<=1;j++){b('ink',j*128,-184,j*120,-53,22,.76,7,'even');for(let i=-2;i<=2;i++)b('ink',j*120,-111,j*120+i*58,163,13,.86,24*i,'tip')}
 if(k==='roots'&&r.habitat==='mist'){
  for(let n=0;n<14;n++){
   const y=n*10-13;
   b('blue',-220,y,-70,y+12,7,.86,24);
   b('blue',-70,y+12,58,y-12,6,.83,-25);
   b('blue',58,y-12,219,y+8,4,.72,18)
  }
 }
 if(k==='roots'&&r.habitat==='wood'){
  for(let n=0;n<30;n++)dab('ochre',rnd()*320-160,rnd()*95+46,7,11,.92)
 }
 if(k==='mud')stones(112,24);
 if(k==='fish')for(let i=0;i<6;i++){const x=rnd()*310-170,y=rnd()*140-12;b('blue',x,y,x+83,y,33,.95);wash('rust',[[x+6,y],[x-19,y+16],[x-19,y-17]],.85);dab('ink',x+62,y-3,3,3,1)}
 break;
 case 'wave':case 'river':case 'lake':
 if(k==='lake')peak(0,0,.85,false);
 for(let i=0;i<28;i++){
  const y=i*7-33;
  if(k==='river')b(i%2?'blue':'slate',-122+i*4,-170,80+i*5,181,13,.61,116);
  else b(i%3?'blue':'slate',-242,y,224,y+9,12,.57,k==='wave'?-154+5*i:12*Math.sin(i))
 }break;
 case 'seedling':b('jade',0,173,6,-72,16,.9,5,'brush');for(let j=0;j<4;j++)b('moss',0,-31-j*19,j%2?-152:148,-77-j*34,64,.83,17);stones(155,9);break;
 case 'shore':if(r.habitat==='mist'){for(let i=0;i<5;i++)tree(i*80-159,121,.49+.2*rnd(),false,true);break}tree(-147,94,.56,false,true);tree(-42,111,.58,false,true);for(let j=0;j<11;j++)b('blue',-180,110+j*6,243,94+j*8,6,.56);break;
 case 'bird':b('slate',-188,-145,10,34,52,.82,-43);b('slate',10,34,215,-111,47,.87,-44);b('ink',-32,48,44,16,26,.8);b('ochre',32,21,80,19,6);break;
 case 'ice':
 if(!/snowflake|freezes/i.test(r.note)){peak(0,42,1,true);break}
 for(let j=0;j<6;j++){
  const a=j*pi/3+pi/6,x=Math.cos(a),y=Math.sin(a);
  b('blue',0,0,x*205,y*205,22,.84,0);
  for(const v of [71,129])for(const sign of [-1,1]){
   b('blue',v*x,v*y,(v+49)*x-sign*53*y,(v+49)*y+sign*53*x,13,.91,0);
   dab('slate',(v+49)*x-sign*53*y,(v+49)*y+sign*53*x,7,7,.71);
  }
  b('paper',0,0,x*179,y*179,4,.85,0)
 }
 break;
 case 'glacier':peak(0,42,1,true);if(k==='glacier')stones(126,11);break;
 case 'moraine':peak(0,8,.68,false);stones(77,38);break;
 case 'lichen':case 'moss':
 wash('slate',[[-238,113],[-137,-114],[78,-142],[221,-16],[189,139],[-62,171]],.78);
 for(let i=0;i<29;i++){const x=rnd()*296-154,y=rnd()*160-99;
 if(k==='lichen')dab(i%2?'ochre':'moss',x,y,12+rnd()*32,9+rnd()*17,.84);
 else cluster(x,y,39,'moss',9)}break;
 case 'wind':for(let i=0;i<17;i++){const x=rnd()*350-208,y=rnd()*202-111;b('ochre',x,y,x+99,y-39,3,.87,11);b('jade',x+79,y-40,x+116,y-84,23,.85,7)}break;
 case 'deer':b('ochre',-150,0,81,0,104,.98,-14,'brush');b('ochre',52,4,118,-116,51,.99);b('ink',96,-117,159,-97,35,.83);
 for(const x of [-112,-87,22,47])b('ink',x,26,x+17,157,12,.83,-6,'tip');
 for(const x of [87,114]){b('ink',113,-117,x-36,-195,6,.98,9);b('ink',x,-161,x+3,-192,4,.91)}break;
 }
}
function paint(c,list,p){
 const n=p*list.length;
 for(let i=0;i<n&&i<list.length;i++)list[i](c,Math.min(1,n-i))
}
const cache=new Map();
function plate(index){
 if(cache.has(index))return cache.get(index);
 const r=design.rows[index],sea=r.habitat==='coast',cold=['alpine','tundra'].includes(r.habitat);
 seed=982+index*523;strokes=[];
 const horizon=H*.602;
 for(let layer=0;layer<3;layer++){
  const pts=[[-260,horizon+66]];
  for(let x=-260;x<=W+280;x+=33)pts.push([x,horizon-40-(cold?145:75)*(3-layer)*.6*(1+Math.sin(x*.007+index+layer)+.4*rnd())]);
  pts.push([W+280,horizon+70]);wash(layer===0?'slate':sea||cold?'blue':'moss',pts,.139+layer*.057,14)
 }
 for(let j=0;j<12;j++)brush('paper',-260,horizon-j*9,W+300,horizon-j*10,42,.28,14);
 const back=strokes;strokes=[];
 for(let j=0;j<54;j++){
  const x=rnd()*(W+390)-270;
  brush(sea?'blue':cold?'slate':j%2?'ochre':'moss',x,horizon+j*3,x+90+rnd()*420,horizon+j*3,9+rnd()*46,.12+rnd()*.22,5)
 }
 if(r.habitat==='wood')for(let i=0;i<16;i++)tree(rnd()*(W+300)-150,horizon,.15+rnd()*.26,true);
 if(!sea)for(let j=0;j<70;j++){
  const x=rnd()*(W+300)-150,y=horizon+rnd()*119;
  for(let i=0;i<4;i++)brush(cold?'ochre':'jade',x,y,x+rnd()*34-17,y-rnd()*49,3+rnd()*4,.37,3)
 }
 const ground=strokes;strokes=[];subject(r);
 const foreground=strokes;
 function bake(list){
  const o=surface(w+Math.ceil(S*400),h);o.scale(S,S);o.translate(200,0);paint(o,list,1);return o.canvas
 }
 const full=surface(640,640);full.translate(320,320);paint(full,foreground,1);
 const obj={back:bake(back),ground:bake(ground),foreground,full:full.canvas};
 if(cache.size>=3)cache.delete(cache.keys().next().value);cache.set(index,obj);return obj
}
const ids=Object.keys(design.rows).map(Number).sort((a,b)=>a-b);
function display(c,i,p,beat){
 const r=design.rows[i],obj=plate(i),q=ss(p),dir=i%2?-1:1;
 const lens=beat?.lens;
 const travel=lens?-lens.x*W*1.5:((beat?.index>=0 ? .55*p+.45*q : q)-.5)*(r.camera==='pan'?244:74);
 c.drawImage(sheet.canvas,0,0,W,H);
 c.globalCompositeOperation='multiply';
 c.drawImage(obj.back,-200-travel*.26,0,obj.back.width/S,H);
 c.globalAlpha=.7;c.drawImage(obj.ground,-200-travel*.65,0,obj.ground.width/S,H);c.globalAlpha=1;
 c.globalCompositeOperation='source-over';
 const x=W*(wide?.5-.075*dir:.5)-travel*.43,y=H*(wide?.441:.475)+(lens?lens.y*H*.58:r.camera==='tilt'?106*(q-.5):0);
 const z=(wide?1.11:1.46)*(lens?.z?(.93+(lens.z-1)*.89):r.camera==='push'?.86+.26*q:r.camera==='pull'?1.12-.28*q:1);
 c.save();c.translate(x,y);c.scale(z,z);
 const progress=ss(.16+.89*p);
 if(['spruce','alder','forest','mangrove','milkweed','meadow'].includes(r.subject))c.transform(1,0,.01*Math.sin(7*p)*ss((p-.66)/.2),1,0,0);
 if(progress===1)c.drawImage(obj.full,-320,-320);
 else paint(c,obj.foreground,progress);
 // Water follows the subject rather than a fixed reveal. The ocean beat lifts vapor.
 if(beat?.index>=0&&/cloud|freezes|^ice$|river|ocean|^rain$/i.test(r.note)&&['cloud','rain','river','wave','ice','glacier'].includes(r.subject)){
  const k=r.subject;
  c.save();
  if(k==='wave'){
   for(let j=0;j<4;j++){
    const f=(p*1.8+j*.23)%1;
    c.globalAlpha=.72*Math.sin(pi*f);
    c.beginPath();c.strokeStyle=C.slate;c.lineWidth=5;
    const x=-164+101*j;
    c.moveTo(x,-17-181*f);c.bezierCurveTo(x-39,-39-181*f,x+36,-64-181*f,x,-90-181*f);c.stroke()
   }
  }
  let dx=-187+374*p,dy=-142+42*Math.sin(TAU*p);
  if(k==='river'){dx=-70+202*p-116*Math.sin(pi*p);dy=-170+351*p}
  if(k==='rain'){dx=80-130*p;dy=-152+334*p}
  if(k==='wave'){dx=-169+338*p;dy=42-153*Math.sin(pi*p)-149*ss((p-.6)/.4)}
  if(k==='ice'){dx=177*(p-.5);dy=273*(p-.5)}
  if(k==='glacier'){dx=33*Math.sin(pi*p);dy=-112+274*p}
  c.translate(dx,dy);
  const radius=1+.18*Math.exp(-beat.phase*6);
  c.scale(radius,radius);
  c.beginPath();c.moveTo(0,-29);c.bezierCurveTo(-6,-12,-31,7,-12,19);
  c.bezierCurveTo(12,34,30,9,0,-29);c.fillStyle='#247e9e';c.fill();
  c.strokeStyle=C.paper;c.lineWidth=3;c.stroke();
  c.beginPath();c.arc(-6,7,4,0,TAU);c.fillStyle=C.paper;c.fill();
  c.restore()
 }
 c.restore();
 const tx=wide?x+dir*410:W*.56,ty=wide?H*.32:H*.219;
 const lx=wide?x+dir*172:x+40,ly=wide?y-65:y-163*z;
 const u=ss(beat?(beat.hit+.34)/.34:(p-.27)/.26);
 c.strokeStyle=C.ink;c.lineWidth=1.45;c.beginPath();c.moveTo(lx,ly);
 c.lineTo(lx+(tx-lx)*u,ly+(ty+11-ly)*u);c.stroke();
 c.save();c.beginPath();c.rect(tx-191,ty-66,382*ss(beat?(beat.hit+.14)/.25:(p-.36)/.26),70);c.clip();
 c.textAlign='center';c.font='46px "Patrick Hand",cursive';c.lineWidth=7;c.strokeStyle=C.paper;
 c.strokeText(r.note,tx,ty,370);c.fillStyle=C.ink;c.fillText(r.note,tx,ty,370);c.fillText(r.note,tx+.3,ty,370);c.restore();
 c.textAlign='left';c.fillStyle=C.ink;
 c.font='21px monospace';c.fillText('Q V   /   '+String(i+1).padStart(2,'0')+'    —    '+String(shots.length).padStart(2,'0'),W*.07,H*.076);
 c.font='italic 55px "Liberation Serif",serif';c.fillText(r.title,W*.07,H*.076+61,W*.67);
 c.beginPath();c.arc(W*.895,H*.093,25,0,TAU);c.fillStyle=C.rust;c.globalAlpha=.86;c.fill();c.globalAlpha=1;
 if(r.caption){
  c.fillStyle=C.ink;c.font='italic '+(wide?41:49)+'px "Liberation Serif",serif';c.textAlign='center';
  const words=r.caption.split(' '),rows=[];
  if(c.measureText(r.caption).width<=W*.86)rows.push(r.caption);
  else{
   let mid=1;
   for(let j=1;j<words.length;j++)if(Math.abs(words.slice(0,j).join(' ').length-r.caption.length/2)<Math.abs(words.slice(0,mid).join(' ').length-r.caption.length/2))mid=j;
   rows.push(words.slice(0,mid).join(' '),words.slice(mid).join(' '))
  }

  rows.forEach((row,j)=>{const cy=H*.886+((1-rows.length)*.5+j)*62;
   c.lineWidth=9;c.strokeStyle=C.paper;c.strokeText(row,W*.5,cy,W*.86);c.fillText(row,W*.5,cy,W*.86)})
  if(beat)c.markSpeech?.(rows,W*.5,H*.886,62,W*.86,C.rust,16);
 }
}
return (c,i,p,t,shot,beat)=>{
 c.scale(S,S);const prev=ids[ids.indexOf(i)-1];
 if(!beat&&prev!==undefined&&t<.63){
  display(c,prev,1);const x=(W+116)*ss(t/.63)-58;
  c.beginPath();c.moveTo(-80,-50);
  for(let y=-50;y<=H+54;y+=6)c.lineTo(x+19*Math.sin(y*.02)+11*Math.sin(y*.1)+5*Math.cos(y*3),y);
  c.lineTo(-80,H+65);c.clip()
 }
 display(c,i,p,beat)
}
