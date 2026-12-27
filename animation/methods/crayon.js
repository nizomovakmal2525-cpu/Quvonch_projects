// The page uses short-edge units. Only the crayon poses step at 12 fps.
const pal={navy:'#302a55',red:'#db4345',yellow:'#ffbd21',green:'#79ac42',teal:'#239f99',pink:'#f77c88',brown:'#97562f',white:'#fffef6',blue:'#418bc5'};
const paper='#f7efdc',D=Math.min(w,h)/1000,W=w/D,H=h/D,pi=Math.PI,tau=2*pi;
const cl=x=>Math.max(0,Math.min(1,x)),ease=x=>1-(1-cl(x))**3;
let seed=10249;
function rand(){seed=seed*16807%2147483647;return seed/2147483647}
function texture(tooth){
 const a=document.createElement('canvas');a.width=a.height=384;
 const o=a.getContext('2d'),d=o.createImageData(384,384);
 for(let i=0;i<384;i++){
  const fibre=rand();
  for(let j=0;j<384;j++){
   const z=(i*384+j)*4,n=.75*rand()+.16*rand()+.09*fibre;
   d.data[z]=d.data[z+1]=d.data[z+2]=tooth?245:n*255;
   d.data[z+3]=tooth?255*cl((.51-n)*3.6):34;
  }
 }
 o.putImageData(d,0,0);return o.createPattern(a,'repeat')
}
const grain=texture(false),wax=texture(true);
let c,tick,pose,f,ink,age;
function local(x,y,s,a,fn){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);fn();c.restore()}
function pen(a,b,width,col){c.lineWidth=width;c.strokeStyle=col;c.beginPath();c.moveTo(...a);c.lineTo(...b);c.stroke()}
function line(points,col='navy',width=1.75){
 const path=new Path2D();path.moveTo(...points[0]);
 for(let i=1;i<points.length;i++){
  const [x,y]=points[i-1],[X,Y]=points[i];
  const n=Math.ceil(Math.hypot(x-X,y-Y)/4);
  for(let k=1;k<=n;k++)path.lineTo(x+(X-x)*k/n+rand()*.62-.31,y+(Y-y)*k/n+rand()*.62-.31)
 }
 c.strokeStyle=pal[col];c.lineWidth=width*(.94+.12*rand());c.stroke(path);
 c.save();c.translate(.42,-.66);c.lineWidth=width*.29;c.stroke(path);c.restore()
}
function shape(points,color){
 const path=new Path2D();for(const p of points)path.lineTo(...p);path.closePath();
 c.fillStyle=paper;c.fill(path);
 c.save();c.clip(path);c.rotate(-.54);
 const ys=points.map(([x,y])=>.514*x+.858*y),lo=Math.min(...ys),hi=Math.max(...ys);
 c.fillStyle=pal[color];c.globalAlpha=.24*ink;c.fill(pathForRect(lo,hi));
 for(let y=lo;y<lo+(hi-lo)*ink;y+=1.57){
  c.globalAlpha=.58+rand()*.4;
  pen([-110,y+rand()*1.4],[110,y+rand()*1.3],1.15+rand()*.98,pal[color])
 }
 c.globalAlpha=1;c.globalCompositeOperation='screen';
 c.fillStyle=wax;c.scale(.48,.48);c.fillRect(-260,-260,520,520);c.restore();
 line([...points,points[0]])
}
function pathForRect(lo,hi){const r=new Path2D();r.rect(-115,lo,230,hi-lo);return r}
function oval(x,y,a,b,k){shape(Array.from({length:36},(_,i)=>[x+a*Math.cos(tau*i/36),y+b*Math.sin(tau*i/36)]),k)}
function dot(x,y,r,k='navy'){c.fillStyle=pal[k];c.beginPath();c.arc(x,y,r,0,tau);c.fill()}
let performanceCue=null,look=0;
function face(x,y,s=1){local(x,y,s,0,()=>{
 const r=performanceCue;
 if(!r){
  for(const i of [-1,1]){
   dot(i*14,5,3.7,'pink');
   if(tick%49===17)line([[i*9-2,0],[i*9+2,0]]);
   else{dot(i*9,0,3.4);dot(i*9-1,-1,1,'white')}
  }
  line([[-4,5],[-2,7],[1,7.5],[4,5]],'navy',1.25);return
 }
 const {emotion:m,level:a,pulse}=r;
 // Brow slope, lid opening, mouth curvature and gaze height.
 const [slope,open,smile,gaze]={
  curious:[0,1,.32,-1],surprised:[0,1.32,0,-1],afraid:[-2,1.19,-.84,0],
  sad:[-2.3,.72,-1,1.4],determined:[2.4,.78,.12,0],happy:[0,.75,1,0],
  relieved:[-.6,.45,.8,.25],calm:[0,.94,.4,0]
 }[m];
 const blink=Math.min(1,Math.abs((age+.63)%3.21-1.65)*11+Math.max(0,pulse-.55)*3);
 for(const i of [-1,1]){
  const X=i*8.4,Y=-6.7-a*(m==='curious'&&i===look?3.6:m==='surprised'?3:0);
  dot(i*13,4.6,2.9,'pink');
  line([[X-i*3.5,Y+slope*a],[X,Y-.6],[X+i*3.5,Y-slope*a]],'navy',1.45);
  const h=(1+(open-1)*a)*blink;
  if((m==='happy'&&a>.77)||(m==='relieved'&&pulse>.52))
    line([[X-3,1],[X-1,-1],[X+1,-1],[X+3,1]],'navy',1.9);
  else if(h<.29)line([[X-3,0],[X+3,0]],'navy',1.7);
  else{
   c.save();c.translate(X,0);c.scale(1,h);
   dot(0,0,4.45);dot(0,0,3.75,'white');
   const pupil=look*(.72+1.05*pulse)+.22*Math.sin(age*4);
   dot(pupil,gaze*.82,2.48);dot(pupil-.68,gaze*.82-.85,.82,'white');c.restore()
  }
  if(m==='sad'&&i===look&&age>1)dot(X,5+6*((age-1)%1),1.3,'blue')
 }
 if(m==='surprised'||m==='afraid'){
  c.save();c.translate(0,7.1);c.scale(m==='afraid'?1.45:.84,1);dot(0,0,1.5+1.7*a);c.restore()
 }else{
  c.beginPath();c.moveTo(-4.7,6);c.quadraticCurveTo(0,6+6*a*smile,4.7,6);
  c.strokeStyle=pal.navy;c.lineWidth=1.72;c.stroke();
  if(m==='happy'){c.fillStyle=pal.navy;c.fill()}
 }
})}
function rays(n,a,b,k,width=2){for(let i=0;i<n;i++)local(0,0,1,i*tau/n,()=>line([[0,a],[0,b]],k,width))}
function leaf(x,y,s,a){local(x,y,s,a,()=>{shape([[0,0],[3,-13],[18,-25],[40,-26],[32,-7],[16,1]],'green');line([[0,0],[31,-20]],'teal',1)})}
function draw(k,r){
 const o=oval,l=line,g=shape;
 switch(k){
 case 'custom':for(const a of r.drawing)g(a.points.map(([x,y])=>[x-50,y-50]),a.color);break;
 case 'seed':g([[-28,6],[-20,-12],[3,-20],[32,-29],[23,2],[11,17],[-9,24],[-24,17]],'brown');face(-3,-1,.79);break;
 case 'sprout':case 'flower':
 l([[0,41],[-4,20],[0,-15]],'green',4);leaf(-1,23,.87,0);leaf(-1,11,.83,-1.98);
 if(k==='flower'){for(let i=0;i<8;i++)local(0,-19,1,tau*i/8,()=>o(0,-20,9,14,'pink'));o(0,-19,17,17,'yellow');face(0,-21,.75)}
 else {leaf(0,-12,1,pose*.15);leaf(0,-12,.98,-2);o(0,39,18,9,'brown')}break;
 case 'tree':g([[-12,43],[-5,-8],[8,-13],[15,43]],'brown');for(let i=-1;i<=1;i++)o(i*21,-14+12*Math.abs(i),22,25,'green');for(let i=-1;i<=1;i++)o(i*23,1-i*6,5,5,'red');break;
 case 'fruit':o(0,3,33,32,'red');l([[0,-24],[4,-44]],'brown',4);leaf(1,-32,.64,.36);face(0,0);break;
 case 'bee':for(const i of [-1,1])o(i*10,-14,12,pose?19:11,'white');o(-4,4,30,17,'yellow');for(const x of [-20,-8])l([[x,-9],[x-4,16]],'navy',5);face(13,1,.67);break;
 case 'sun':rays(15,32,41+pose*4,'yellow',4);o(0,0,28,28,'yellow');face(0,-3);break;
 case 'rain':case 'cloud':
 for(let i=-1;i<=1;i++)o(i*22,-10+9*Math.abs(i),20,17,i?'white':'blue');
 face(0,-12,.76);if(k==='rain')for(let i=0;i<7;i++)l([[i*10-31,20+(i+pose)%2*9],[i*10-35,29+(i+pose)%2*9]],'blue',2.8);break;
 case 'snowflake':for(let i=0;i<6;i++)local(0,0,1,tau*i/6,()=>{l([[0,0],[0,44]],'blue',4);for(const y of [20,31])l([[-9,y+8],[0,y],[9,y+8]],'teal',3)});o(0,0,14,14,'white');face(0,-2,.61);break;
 case 'snowman':o(0,18,28,26,'white');o(0,-18,21,21,'white');l([[-22,0],[19,2],[28,19]],'red',7);face(0,-21);g([[0,-16],[23,-13],[0,-11]],'yellow');break;
 case 'mountain':g([[-50,35],[-8,-43],[7,-36],[49,35]],'blue');g([[-25,-11],[-8,-43],[7,-36],[22,-11],[9,-19],[1,-8],[-10,-19]],'white');break;
 case 'drop':g([[0,-43],[16,-15],[25,5],[23,23],[12,33],[-9,34],[-22,24],[-26,5],[-19,-13]],'blue');face(0,6);break;
 case 'river':g([[-44,-35],[5,-18],[-20,0],[33,36],[54,32],[1,0],[25,-19],[-18,-35]],'teal');l([[-23,-29],[13,-18],[-9,0],[39,33]],'white');break;
 case 'boat':case 'sail':
 if(k==='sail'){l([[-6,15],[-6,-45]],'brown',3);g([[-5,-43],[32,1],[-5,1]],'red')}
 else g([[-30,13],[0,-27],[31,14]],'yellow');
 g([[-49,-3],[-27,27],[27,27],[49,-3],[0,12]],k==='boat'?'white':'teal');l([[0,12],[-20,24]]);face(2,15,.63);break;
 case 'bottle':g([[-19,37],[-21,-12],[-9,-24],[-9,-39],[9,-39],[8,-23],[19,-15],[20,37]],'teal');g([[-13,19],[-9,-11],[13,-7],[9,22]],'white');l([[-10,-40],[10,-40]],'brown',6);break;
 case 'island':o(0,26,48,15,'yellow');l([[-8,25],[-6,-6],[5,-22]],'brown',6);leaf(4,-20,1,.13);leaf(4,-20,1,-1.8);leaf(5,-21,.92,.84);break;
 case 'fish':case 'whale':
 g([[-23,4],[-47,-17+pose*6],[-44,19],[-23,12]],'teal');o(5,5,34,k==='fish'?19:27,k==='fish'?'yellow':'blue');face(19,0,.84);
 if(k==='whale')for(let i=-1;i<=1;i++)l([[2,-21],[2,-35],[i*9,-41],[i*16,-35]],'teal',3);else l([[-11,0],[0,7],[-11,11]]);break;
 case 'shore':o(0,19,52,20,'yellow');for(let i=0;i<4;i++)o(18*i-30,7-i*4,10,7,'brown');break;
 case 'shell':g([[-16,27],[-43,-9],[-31,-25],[-14,-33],[14,-33],[31,-25],[43,-9],[16,27]],'pink');for(let i=-2;i<=2;i++)l([[0,24],[i*14,-24]],'red');break;
 case 'star':g(Array.from({length:10},(_,i)=>[(i%2?22:47)*Math.sin(i*pi/5),-(i%2?22:47)*Math.cos(i*pi/5)]),'yellow');face(0,-4);break;
 case 'lighthouse':g([[-23,40],[-13,-28],[13,-28],[23,40]],'white');for(const y of [1,23])l([[-16,y],[16,y]],'red',10);o(0,-26,16,13,'yellow');g([[-22,-33],[0,-47],[22,-33]],'red');break;
 case 'rainbow':['red','yellow','green','blue'].forEach((col,i)=>l(Array.from({length:24},(_,j)=>[(44-i*6)*Math.cos(j*pi/23),19-(44-i*6)*Math.sin(j*pi/23)]),col,6));break;
 case 'leaf':leaf(-30,20,1.65,0);break;
 case 'child':for(let i of [-1,1]){l([[i*8,17],[i*(10+pose*4),38]],'navy',6);const a=performanceCue,m=a?.emotion;
 const up=a?({afraid:-1,surprised:-1,happy:-.8,sad:1,relieved:.8}[m]??(i===look?-.46:.63))*a.level:i*pose*.65;
 const hand=[i*(m==='afraid'?15:26),up*23+2*Math.sin(age*6)];
 l([[i*12,0],[i*21,hand[1]*.46+3],hand],'red',6);dot(...hand,4,'yellow')}
 g([[-13,-7],[12,-7],[19,23],[-19,23]],'red');o(0,-22,22,21,'yellow');g([[-23,-19],[-20,-37],[-8,-46],[12,-43],[23,-30],[22,-18],[9,-32],[-5,-27],[1,-33]],'brown');face(0,-22);break;
 case 'bird':o(0,1,26,22,'red');g([[-8,9],[-40,-21*pose],[-26,12]],'pink');g([[24,-5],[38,1],[24,5]],'yellow');dot(13,-5,3);break;
 case 'kite':l([[0,14],[10,27],[-8,35],[4,46]]);g([[0,-46],[29,-19],[0,22],[-29,-19]],'red');g([[0,-46],[29,-19],[0,22]],'yellow');break;
 case 'home':g([[-37,35],[-37,-12],[0,-38],[37,-12],[37,35]],'yellow');g([[-46,-10],[0,-46],[46,-10],[36,-7],[0,-32],[-35,-7]],'red');g([[-23,34],[-23,1],[-2,1],[-2,34]],'brown');o(18,6,10,10,'blue');break;
 }
}
function landscape(r,p){
 const sea=r.backdrop==='sea',night=r.backdrop==='night',winter=r.backdrop==='snow';
 seed=563;
 // A wet edge travels in bristled bands. The wax marks retain the page colour.
 if(night||sea||winter){
  const y=sea?H*.575:-180,depth=sea?H*.23:H*.83+180;
  const edge=(W+520)*ease((p-.06)/.64)-260;
  c.save();c.beginPath();
  for(let j=0;j<depth;j+=7){
   const x=edge+Math.sin(j*.019)*28+rand()*27;
   c.fillStyle=night?'#32315a':'#3689b7';c.globalAlpha=(night?.72:winter?.17:.43)+rand()*.16;
   c.fillRect(-230,y+j,Math.max(0,x+230),8);c.fillRect(x,y+j,4+rand()*12,8);
   c.rect(-230,y+j,Math.max(0,x+230),8)
  }
  c.clip();
  for(let i=0;i<86;i++){
   const x=rand()*W,b=y+rand()*depth;
   c.globalAlpha=.63+.32*Math.sin(i+age*5);
   pen([x-8,b],[x+8,b],3,pal.white);
   if(!sea)pen([x,b-8],[x,b+8],3,pal.white)
  }
  c.restore()
 }
 if(!night&&!sea&&r.backdrop!=='sky'){
  for(let i=0;i<3;i++){
   const yy=H*(.58+i*.069);
   c.fillStyle=winter?['#c3d9df','#e9f5f6','#fffdf8'][i]:['#c3cf8d','#a7c268','#89ae57'][i];
   c.beginPath();c.moveTo(-250,H);
   for(let x=-250;x<W+300;x+=9)c.lineTo(x,yy+Math.sin(x*.005+i*3)*49+rand()*5);
   c.lineTo(W+280,H);c.fill()
  }
  for(let i=0;i<450;i++){
   const x=rand()*(W+400)-200,y=H*(.65+rand()*.24);
   pen([x,y],[x+9,y-23],2+rand()*4,winter?'#fffffeab':'#637c3745')
  }
 }
 if(r.backdrop==='garden'){
  for(let i=0;i<11;i++){
   const x=rand()*W,y=H*(.71+.055*rand());
   pen([x,y],[x+4,y-41],4,pal.teal);
   for(let j=0;j<5;j++)dot(x+4+11*Math.sin(tau*j/5),y-41+11*Math.cos(tau*j/5),8,i%2?'white':'pink');
   dot(x+4,y-41,7,'yellow')
  }
 }
 for(let i=0;i<2;i++){
  const x=W*(i?.81:.16),y=H*(i?.16:.24);
  local(x,y,1.8,0,()=>{if(night&&r.hero!=='star'&&r.companion!=='star')draw('star',r);else if(night)rays(4,1,8,'white',2);else{line([[-53,4],[-47,-8],[-32,-11],[-24,-7],[-16,-23],[1,-25],[17,-18],[22,-5],[34,-10],[49,-6],[55,3],[-53,4]],'blue',1.5)}})
 }
}
function lettering(str,p){
 const size=W>H?54:63;
 c.textAlign='left';c.textBaseline='middle';c.font=size+'px "Patrick Hand",cursive';
 const lines=[];let line='';
 for(const word of str.split(' ')){
  if(line&&c.measureText(line+' '+word).width>W*.85){lines.push(line);line=''}
  line+=(line?' ':'')+word
 }
 if(line)lines.push(line);
 c.markSpeech?.(lines,W/2,H*.897,size*1.12,W*.91,pal.navy,size*.48);
 let remain=Math.ceil([...str].length*cl(age/.35));
 lines.forEach((v,i)=>{
  const len=c.measureText(v).width,y=H*.897+(i-(lines.length-1)/2)*size*1.12;
  local(W/2,y,Math.min(1,(W*.91)/(len||1),H*.31/(size*1.16*lines.length)),0,()=>{
   for(let k=-size*.62;k<size*.61;k+=4)pen([-len/2-15-rand()*13,k],[len/2+15+rand()*13,k],7,paper);
   let x=-len/2;c.fillStyle=pal.navy;
   for(const ch of v){
    if(remain-->0)local(x,rand()*2,1,(rand()-.5)*.065,()=>c.fillText(ch,0,0));
    x+=c.measureText(ch).width
   }
  })
 })
}
return (ctx,index,p,t,shot,beat)=>{
 performanceCue=null;
 const reaction=beat?beat.acting:(rPreview(design.rows[index]));
 function rPreview(row){return row.emotion?{emotion:row.emotion,level:.85,pulse:.5}:null}
 c=ctx;const r=design.rows[index],end=index===shots.length-1;
 age=t;tick=Math.floor(t*12);pose=(tick>>2)%2;f=tick/12;
 c.scale(D,D);c.lineCap='round';c.lineJoin='round';
 c.fillStyle=paper;c.fillRect(0,0,W,H);
 const zoom=r.camera==='push'?1+.14*p:r.camera==='track'?1.12:1;
 c.save();c.translate(W*.5,H*.45);c.scale(zoom,zoom);
 c.translate(-W*.5+(r.camera==='pan'?(.5-p)*W*.19:0),-H*.45);
 ink=1;landscape(r,p);
 const a=r.action,dx=a==='glide'?(p-.5)*.32:0;
 const dy=a==='rise'?.16-.29*p:a==='dive'?.25*p-.12:.024*Math.sin(3*f);
 const angle=a==='tumble'?f*1.8:a==='rock'?.21*Math.sin(f*3):.045*Math.sin(f*4);
 const floating=['boat','whale','fish','sail','island','shore','shell'].includes(r.hero);
 const x=W*((index%2?.59:.41)+dx),y=H*((floating?.475:.423)+dy);
 let u=W*(index%2?.185:.815),v=H*(.54+.036*Math.cos(f*3));
 const pair=r.hero+'-'+r.companion;
 if(pair==='whale-boat'){u=x+99;v=y-186-24*Math.cos(f*3)}
 if(pair==='rain-boat'||pair==='rain-child'||pair==='rain-flower'){
  u=x;v=H*.692;
  for(let j=0;j<19;j++){
   const X=x+(j*127%300)-150,Y=y+110+(j*81+f*265)%(H*.16);
   pen([X,Y],[X-7,Y+25],5,pal.blue)
  }
 }
 if(pair==='flower-bee'||pair==='tree-bird'){
  u=x+125+Math.cos(f*2)*105;v=y-180+Math.sin(f*2)*67
 }
 if(pair==='seed-tree'){u=x+115;v=y-H*.189}
 if(pair==='fish-boat'){u=x+160;v=y-161}
 if(pair==='kite-child'){
  line([[x,y+70],[x+34,(y+v)/2],[u,v]],'navy',3)
 }
 if(pair==='leaf-snowflake'){u=x;v=y+135}
 if(pair==='child-shell'){u=x+168;v=y-10}

 const hiding=pair==='star-cloud'&&reaction?.emotion==='sad';
 if(hiding){
  const cover=ease((p-.21)/.48);
  u+=(x-u)*cover;v=y+188+28*Math.sin(t*2)
 }
 if(pair==='child-star'){v=H*.255;u=W*.775}
 if(pair==='star-child'&&reaction?.emotion==='determined'){
  const shine=ease((p-.42)/.45);
  const light=c.createRadialGradient(x,y,20,x,y,600);
  light.addColorStop(0,'#ffed92');light.addColorStop(1,'#ffe58a00');
  c.save();c.globalAlpha=shine;c.fillStyle=light;c.fillRect(x-600,y-600,1200,1200);
  for(let j=0;j<12;j++)local(x,y,1,j*tau/12+t*.16,()=>pen([0,284],[0,290+shine*76],9,pal.yellow));
  c.restore()
 }
 const foreground=hiding||['flower-bee','tree-bird','child-shell'].includes(pair);
 function second(){
  seed=892+tick;ink=ease((p-.24)/.45);
  if(reaction&&['child','star'].includes(r.companion)){
   performanceCue={emotion:r.companion==='star'?'afraid':p>.5?'happy':'curious',level:.86,pulse:reaction.pulse};
   look=x>u?1:-1
  }
  local(u,v,(hiding?6.8:W>H?3.05:2.64)*ease((p-.1)*5),hiding?0:-.12,()=>draw(r.companion,r));
  performanceCue=null
 }
 if(!foreground&&r.companion!=='none')second();
 seed=861+tick;ink=ease((f-.12)/.98);
 const scale=(a==='grow'?3.4+3.5*p:W>H?5.7:6.1);
 local(x,y,scale,angle,()=>{
  if(f<.58){c.beginPath();c.rect(-60,-60,120,18+108*ease(f/.58));c.clip()}
  performanceCue=reaction;look=u>x?1:-1;
  if(reaction){
   const {emotion:m,level:b,pulse}=reaction;
   const sway=Math.sin(t*3.6);
   const lift=({surprised:-7,happy:-5,sad:4,relieved:2,determined:-2}[m]||0)*pulse;
   c.translate(m==='afraid'?Math.sin(t*31)*b*1.2:0,lift);
   c.rotate(look*b*({curious:.18,sad:-.13,afraid:-.14,determined:.105}[m]||0));
   const stretch=1+.016*sway+lift*-.008;
   c.scale(1/stretch,stretch);
   if(r.hero==='star'){
    const halo=c.createRadialGradient(0,0,13,0,0,54);
    halo.addColorStop(0,'#ffcf42bf');halo.addColorStop(1,'#ffcf4200');
    c.fillStyle=halo;c.fillRect(-54,-54,108,108)
   }
  }
  draw(r.hero,r);performanceCue=null
 });
 if(foreground)second();
 c.fillStyle=grain;c.fillRect(-300,-200,W+600,H+400);c.restore();
 if(r.caption)lettering(r.caption,p);
 const shade=c.createRadialGradient(W/2,H/2,100,W/2,H/2,Math.hypot(W,H)*.53);
 shade.addColorStop(0,'#865b1e00');shade.addColorStop(1,'#71411e23');c.fillStyle=shade;c.fillRect(0,0,W,H);
 if(index>0&&t<.35){
  const edge=W*(1-ease(t/.35));
  c.fillStyle='#a479473a';c.fillRect(0,0,edge+10,H);
  c.fillStyle=paper;c.beginPath();c.moveTo(0,0);c.lineTo(edge,0);c.lineTo(edge*.95,H);c.lineTo(0,H);c.fill()
 }
}
