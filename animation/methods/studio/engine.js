// Fixed Studio renderer. All dimensions are logical pixels or percentages of the drawing stage.
const {style,rows}=design, W=w/Math.min(w,h)*720,H=h/Math.min(w,h)*720;
const wide=W>H,portrait=H>W,pi=Math.PI,tau=2*pi;
const palettes={
 op40:['#2138c8','#0e9f7a','#f4e04d','#12193a','#fffefa'],
 op41:['#4d7cfe','#3fd8ae','#ffc84a','#ff6b5e','#fff4e2'],
 op44:['#effaff','#91b9dc','#ffcc79','#183a70','#ffffff'],
 op76:['#55ffa6','#9afece','#edfff5','#37b982','#86eccc'],
 op93:['#342d50','#534764','#a26a46','#da9557','#ffd29f']
};
const C=palettes[style],blue=style==='op44',scope=style==='op76',space=style==='op41',thermal=style==='op93',geo=style==='op40';
const bg=geo?'#f8f7f3':blue?'#1c4179':space?'#1d2052':scope?'#020c07':'#100e1c';
const ink=geo?C[3]:blue?C[0]:scope?C[1]:'#fff4e2',accent=geo?C[0]:scope?C[0]:thermal?'#73ffc4':C[2];
const midX=wide?W*.31:W/2,midY=portrait?H*.47:H*.46;
const side=portrait?650:wide?535:396,rad=pi/180;
const clamp=x=>Math.min(1,Math.max(0,x)),ease=x=>clamp(x)**2*(3-2*clamp(x)),lerp=(a,b,u)=>a+(b-a)*u;
const rand=i=>{const x=Math.sin(i*24.8621)*34789;return x-Math.floor(x)};
function canvas(width,height){const el=document.createElement('canvas');el.width=width;el.height=height;return el}
let c;
function rect(x,y,a,b,color){c.fillStyle=color;c.fillRect(x,y,a,b)}
function line(x,y,a,b,color,size=2){c.beginPath();c.moveTo(x,y);c.lineTo(a,b);c.lineWidth=size;c.strokeStyle=color;c.stroke()}
function dot(x,y,r,color,size=0){
 c.beginPath();c.arc(x,y,r,0,tau);
 if(size){c.lineWidth=size;c.strokeStyle=color;c.stroke()}else{c.fillStyle=color;c.fill()}
}
function text(str,x,y,size,color=ink,align='center',max=620){
 c.fillStyle=color;c.font=(geo||space?'900 ':'bold ')+size+'px '+(geo||space?'sans-serif':'monospace');
 c.textAlign=align;c.fillText(str,x,y,max)
}
function pathFor(k){
 const path=new Path2D();
 if(k[0]==='M'||k[0]==='m')return new Path2D(k);
 switch(k){
 case 'rect':case 'hatch':case 'grid':case 'bar':path.rect(0,0,100,100);break;
 case 'arc':path.arc(50,50,49,pi,tau);break;
 case 'line':path.moveTo(0,50);path.lineTo(100,50);break;
 case 'spring':for(let j=0;j<=32;j++)path.lineTo(j*100/32,50+47*Math.sin(j*pi/2));break;
 case 'triangle':return new Path2D('M50 0L100 100H0Z');
 case 'arrow':return new Path2D('M0 36H64V0L100 50L64 100V64H0Z');
 case 'gear':case 'star':{
  const n=k==='gear'?48:10;
  for(let j=0;j<n;j++){
   const r=k==='gear'?(j%4<2?50:41):(j%2?21:50),a=j*tau/n-pi/2;
   path.lineTo(50+r*Math.cos(a),50+r*Math.sin(a))
  }
  path.closePath();break
 }
 default:path.arc(50,50,49,0,tau)
 }
 return path
}
for(const row of Object.values(rows))for(const a of row.layers)a.path=pathFor(a.shape);
function pose(a,u){
 return [a.x+a.dx*u,a.y+a.dy*u,lerp(1,a.scale,u),(a.angle+a.turn*u)*rad]
}
function layer(a,u,heat=false){
 const [x,y,z,ang]=pose(a,u),k=a.shape;
 const col=heat?'rgb('+Math.round(24+55*lerp(a.color,a.endHeat,u)) +',0,0)':C[a.color];
 const sx=Math.max(.012,a.w*z/100),sy=Math.max(.012,a.h*z/100);
 const weight=(scope?.48:blue?.52:1.1)/Math.max(.03,Math.max(sx,sy));
 c.save();c.translate(x,y);c.rotate(ang);c.scale(sx,sy);c.translate(-50,-50);
 c.lineWidth=weight;c.strokeStyle=col;c.fillStyle=col;
 const open=['ring','arc','line','spring','ripple','grid'].includes(k);
 if(open||blue||scope){
  if(blue&&!open){c.fillStyle='#1a3a6d';c.fill(a.path)}
  c.stroke(a.path)
 }else c.fill(a.path);
 if(['hatch','grid','bar'].includes(k)){
  c.save();c.clip(a.path);
  const mark=blue||k==='grid'?col:heat?'#600000':bg;
  for(let j=-100;j<200;j+=k==='bar'?25:11){
   line(j,0,j+(k==='hatch'?100:0),100,mark,weight*.52);
   if(k==='grid')line(0,j,100,j,mark,weight*.52)
  }
  c.restore()
 }
 if(k==='gear'||k==='wheel'){
  const inner=scope||blue?col:heat?'#300000':bg;
  for(let j=0;j<6;j++){
   const t=j*tau/6;line(50,50,50+37*Math.cos(t),50+37*Math.sin(t),inner,weight*.72)
  }
  dot(50,50,14,inner);dot(50,50,7,col)
 }
 if(k==='ripple')for(let j=0;j<3;j++)dot(50,50,2+((u+j/3)%1)*46,col,weight*.8);
 if(k==='planet'&&!heat){
  c.save();c.clip(a.path);
  if(!blue&&!scope){dot(74,55,54,C[(a.color+1)%5]);dot(65,45,52,col)}
  for(let j=0;j<3;j++)line(5,25+j*19,96,25+j*19,blue||scope?col:C[(a.color+1)%5],weight*1.6);
  c.restore()
 }
 c.restore()
}
function picture(row,x,y,size,u,heat=false){
 c.save();c.translate(x-size/2,y-size/2);c.scale(size/100,size/100);
 c.beginPath();c.rect(0,0,100,100);c.clip();
 for(const a of row.layers)layer(a,u,heat);
 c.restore()
}
const sheet=canvas(Math.ceil(W),Math.ceil(H));
c=sheet.getContext('2d');rect(0,0,W,H,bg);
if(blue||geo){
 for(let j=0;j<42000;j++)rect(rand(j)*W,rand(j+42000)*H,1,1,blue?'#ecfaff19':'#12193a0c');
 for(let x=0;x<W;x+=45)line(x,0,x,H,blue?'#315589':'#dedfea',1);
 for(let y=0;y<H;y+=45)line(0,y,W,y,blue?'#315589':'#dedfea',1)
}
if(scope)for(let x=0;x<W;x+=8)for(let y=0;y<H;y+=8)
 if(x%64===0||y%64===0)rect(x,y,1.5,1.5,'#174830');
function spaceView(row,i,p,u){
 for(let j=0;j<195;j++){
  const x=(rand(j)*W+(i+p)*(j%7+3))%W,y=rand(j+410)*H;
  dot(x,y,j%13?1.3:2.7,j%4?'#9298d4':ink)
 }
 const [x,y]=pose(row.layers[0],u),dx=x/100-.5,dy=y/100-.5;
 const zoom=Math.pow(1.52,u),size=side*zoom;
 const cx=midX-dx*(size-side)*1.5,cy=midY-dy*(size-side)*1.5;
 const tx=cx+dx*size,ty=cy+dy*size;
 c.save();c.beginPath();c.rect(midX-side*.51,midY-side*.51,side*1.02,side*1.02);c.clip();
 dot(midX,midY,side*.465,'#252a63');dot(midX,midY,side*.39,'#30367c');
 picture(row,cx,cy,size,u);
 c.restore();
 const gx=midX+(dx>0?-.35:.35)*side,gy=midY+(dy>0?-.34:.34)*side+10*Math.sin(p*tau);
 c.setLineDash([3,10]);line(gx,gy,tx,ty,accent,3);dot(tx,ty,32+7*p,accent,2);c.setLineDash([]);
 dot(tx,ty,23,accent,2);
 rect(gx-54,gy-10,108,20,C[0]);dot(gx,gy,31,accent);dot(gx,gy,24,ink);dot(gx,gy,19,bg);
 dot(gx+(dx>0?7:-7),gy-4,10,C[0]);dot(gx+2,gy-8,5,ink);
 text('×'+zoom.toFixed(2),W-40,H*.069,23,accent,'right')
}
function blueprint(row,i,p,u){
 c.strokeStyle=ink;c.lineWidth=1.5;c.strokeRect(21,21,W-42,H-42);
 c.setLineDash([14,7,2,7]);line(midX,midY-side*.5,midX,midY+side*.5,C[1],1);
 line(midX-side*.5,midY,midX+side*.5,midY,C[1],1);c.setLineDash([]);
 const size=side*(.91+.09*u);
 picture(row,midX,midY,size,u);
 const [x,y]=pose(row.layers[0],u),tx=midX+(x/100-.5)*size,ty=midY+(y/100-.5)*size;
 const ax=midX+(x>50?-.41:.41)*side,ay=midY+(y>50?-.37:.37)*side;
 line(tx,ty,ax,ay,ink,1.5);dot(tx,ty,5,accent);dot(ax,ay,22,bg);dot(ax,ay,22,ink,2);
 text(String(i+1),ax,ay+7,20);
 const base=midY+side*.493;
 line(midX-size*.44,base,midX+size*.44,base,C[1]);
 for(const d of [-1,1])line(midX+d*size*.44,base-10,midX+d*size*.44,base+10,C[1])
}
function scopeView(row,p,u){
 const [cycles,amp,start,end]=row.signal,phase=lerp(start,end,u);
 c.save();c.shadowColor=C[0];c.shadowBlur=7;
 const d=wide?415:portrait?300:170;
 picture(row,wide?W*.25:midX,wide?H*.47:portrait?H*.302:H*.303,d,u);
 const sx=wide?W*.486:58,len=wide?W*.467:W-116;
 const y0=wide?H*.265:portrait?H*.49:H*.47,dy=wide?H*.17:H*.112;
 const ampPx=dy*.42/(1+amp);
 for(let j=0;j<3;j++){
  const y=y0+j*dy;
  line(sx,y,sx+len,y,'#288965',1);
  text(['A','B','Σ'][j],sx-24,y+7,21,C[1]);
  const f=q=>{
   const a=q*cycles*tau-p*tau*2,b=amp*Math.sin(a*(row.ratio??1)+phase*rad);
   return y-ampPx*[Math.sin(a),b,Math.sin(a)+b][j]
  };
  c.beginPath();for(let k=0;k<=480;k++)c.lineTo(sx+k*len/480,f(k/480));
  c.strokeStyle=C[0];c.lineWidth=2.4;c.stroke();dot(sx+p*len,f(p),4,C[2])
 }
 text('Δφ '+Math.round(phase)+'°',W-42,H*.071,22,C[2],'right');c.restore()
}
const sensor=canvas(192,192),field=canvas(192,192);
const iron=['090819','2c1077','73109b','bf1c7f','ed4d38','ff9827','ffeb56','ffffee'];
const lut=Array.from({length:256},(_,i)=>{
 const t=i/255*6.999,j=Math.floor(t);
 return [0,2,4].map(k=>lerp(parseInt(iron[j].slice(k,k+2),16),parseInt(iron[j+1].slice(k,k+2),16),t-j))
});
function infrared(row,p,u){
 const main=c;
 c=field.getContext('2d');rect(0,0,192,192,'#210000');picture(row,96,96,192,u,true);
 c=sensor.getContext('2d',{willReadFrequently:true});c.filter='none';rect(0,0,192,192,'#210000');
 c.filter='blur('+(row.mode==='spread'?1+u*10:1.2)+'px)';c.drawImage(field,0,0);
 const data=c.getImageData(0,0,192,192),d=data.data;
 const [x,y]=pose(row.layers[0],u),mx=clamp(x/100),my=clamp(y/100);
 const level=d[(Math.round(mx*191)+192*Math.round(my*191))*4];
 for(let k=0;k<d.length;k+=4){
  const j=Math.round(clamp((d[k]+(rand(k+p)-.5)*6+1.2*Math.sin(k%768))/255)*255);
  [d[k],d[k+1],d[k+2]]=lut[j]
 }
 c.putImageData(data,0,0);c=main;
 const sx=midX-side/2,sy=midY-side/2;
 c.drawImage(sensor,sx,sy,side,side);
 if(row.mode==='scan'){
  const edge=sx+side*u;
  c.save();c.beginPath();c.rect(edge,sy,side*(1-u),side);c.clip();
  rect(sx,sy,side,side,'#231d28');picture(row,midX,midY,side,u);c.restore();line(edge,sy,edge,sy+side,ink)
 }
 const tx=sx+mx*side,ty=sy+my*side;
 dot(tx,ty,16,ink,2);line(tx-25,ty,tx+25,ty,ink);line(tx,ty-25,tx,ty+25,ink);
 for(let j=0;j<256;j++)rect(sx+side-20,sy+side*(1-j/256),14,-side/256-1,'rgb('+lut[j].join(',')+')');
 text('IR / SIM   '+Math.round(level/255*100)+'%',W-44,H*.068,21,accent,'right')
}
return (ctx,i,p)=>{
 c=ctx;c.scale(w/W,h/H);c.lineJoin='round';c.lineCap='round';c.drawImage(sheet,0,0);
 const row=rows[i],u=ease(p);
 if(blue)blueprint(row,i,p,u);
 else if(scope)scopeView(row,p,u);
 else if(space)spaceView(row,i,p,u);
 else if(thermal)infrared(row,p,u);
 else{
  rect(0,0,W,14,C[0]);rect(0,H*.747,W,H*.253,C[0]);
  picture(row,midX,midY,side*(.93+.07*u),u)
 }
 const tag=({op40:'FORM',op41:'ZOOM',op44:'FIG.',op76:'● RUN',op93:'● REC'})[style];
 text(tag+'   /   '+String(i+1).padStart(2,'0'),42,H*.069,22,geo?ink:accent,'left');
 const center=wide&&!scope?W*.785:W/2;
 text(row.title,center,(wide&&!scope)?H*.39:H*.141,portrait?58:wide&&!scope?45:36,ink,'center',wide&&!scope?W*.36:W*.85);
 const detailY=wide&&!scope?H*.551:portrait?H*.796:H*.778;
 text(row.detail,center,detailY,portrait?36:27,geo&&!wide?C[4]:accent,'center',wide&&!scope?W*.34:W*.85);
 line(42,H*.937,W-42,H*.937,geo?C[3]:'#556381',3);
 line(42,H*.937,42+(W-84)*(i+p)/shots.length,H*.937,geo?C[2]:accent,6)
}
