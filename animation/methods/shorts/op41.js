const night='#1d2052',ring='#30367c',blue='#4d7cfe',mint='#3fd8ae',coral='#ff6b5e',sun='#ffc84a',cream='#fff4e2',mist='#9298d4';
function oval(x,y,w,h,col){
 c.beginPath();c.ellipse(x,y,w,h,0,0,tau);fill(col)
}
function disc(x,y,r,col,shade){
 circle(x,y,r,shade);c.save();c.clip();circle(x-r*.3,y-r*.27,r*1.07,col);c.restore()
}
function sub(x,y,z,p){
 local(x,y,-.06+.06*sin(tau*p),()=>{
  c.scale(z,z);
  rect(-24,-57,51,44,'#e14b45');rect(-9,-90,12,39,cream);rect(-9,-90,34,12,cream);
  rect(-125,-5,263,12,cream);oval(-128,1,9,11+24*Math.abs(sin(6*tau*p)),mint);
  oval(0,0,114,47,'#e14b45');oval(0,-11,111,36,coral);
  for(let x=-55;x<85;x+=55){circle(x,-8,18,cream);circle(x,-8,13,night);circle(x-3,-12,5,blue)}
 })
}
function guide(x,y,angle){
 local(x,y,angle,()=>{
  rect(-83,-8,166,16,mist);
  for(let a of [-76,48]){rect(a,-17,28,34,blue);rect(a,-1,28,3,night)}
  circle(0,0,40,sun);circle(0,0,31,cream);circle(0,0,24,night);
  circle(7,0,15,blue);circle(14,-5,6,cream);circle(0,-43,7,coral)
 })
}
function target(x,y,p){
 c.save();c.setLineDash([5,12]);circle(x,y,55+8*p,sun,3);c.restore();
 circle(x,y,42,sun,3);
}
function space(x,y,r){
 local(x,y,-.32,()=>{
  oval(0,0,2*r,.43*r,sun);oval(0,0,r*1.6,.31*r,night);
  disc(0,0,r,'#ffdf96','#e79247');
  c.beginPath();c.ellipse(0,0,1.8*r,.37*r,0,0,Math.PI);stroke(sun,.12*r)
 })
}
function earth(x,y,r){
 circle(x,y,r*1.15,ring);disc(x,y,r,blue,'#3a5fd9');oval(x-r*.35,y-r*.28,.41*r,.32*r,mint);oval(x+r*.24,y+r*.26,.2*r,.45*r,mint)
}
return draw((i,p,u)=>{
 rect(0,0,720,1280,night);
 for(let j=1;j<190;j++){
  const x=noise(j)*720,y=(noise(j*1.7)*1280+(p+i)*(8+j%11))%1280;
  circle(x,y,j%13?1.5:3,j%6?mist:cream)
 }
 let view=0;
 const scene=['SOS FROM TITAN','ALIEN WAVES','UPLINK','THE RELAY','THE DISTANCE','LIGHT SPEED','FIRST CONTACT','THE ANSWER','ROUND TRIP','NO TIME TO WAIT','ON ITS OWN'][i];
 label('D E E P    S P A C E     /     0 1',40,91,21,mist,'left');
 label(scene,38,184,64,cream,'left');
 if(i<3||i>8){
  const level=660+26*sin(tau*p),z=i===2?1.1-.7*u:1.25;
  if(i===0)space(390,397,123-26*u);
  if(i===1||i===9||i===10){
   for(let j=0;j<3;j++)circle(481,431,142-j*33,['#543151','#aa514c',sun][j]);
   for(let j=0;j<5;j++)oval((800+181*j-78*(p+i))%950-120,383+j*51,140,10,'#de7550');
  }
  for(let k=0;k<3;k++){
   c.beginPath();c.moveTo(0,1280);
   for(let x=0;x<=720;x+=4)c.lineTo(x,652+k*104+26*sin(x/70+tau*p+k));
   c.lineTo(720,1280);fill([blue,'#394996','#292e65'][k]);
   if(k===0)sub(i>8?177+150*(i===9?u:1-u):360, i===2?mix(801,level-27,u):i===1?level:level+53,z,p);
  }
  if(i===2){
   guide(360,310,.06*sin(tau*p));
   for(let j=0;j<3;j++){c.beginPath();c.arc(360,level-85,10+(j+p*3)%3*69,-2,-1.13);stroke(sun,6)}
  }
  if(i>8){
   for(let k=0;k<7;k++){
    const x=602+26*k-90*(i===9?u:1-u);c.beginPath();c.moveTo(x-87,887);c.lineTo(x,540+noise(k)*209);c.lineTo(x+70,887);fill(k%2?'#563955':'#714163')
   }
   if(i===10){c.setLineDash([5,12]);line(sun,4,[377,780],[280,855],[110,855]);c.setLineDash([]);target(110,855,p)}
  }
 }else{
  // The width of the frame in km. Planet radii and signal displacement share
  // this camera. The locator circles are screen-space annotations, not planets.
  const logMix=(a,b,t)=>a*(b/a)**t;
  const wide=2.15e9,dist=1.5e9;
  const angle=-.76;
  if(i===3)view=logMix(9200,35000,u);
  if(i===4)view=logMix(35000,wide,u);
  if(i===5||i===8)view=wide;
  if(i===6||i===7)view=logMix(wide,18500,i===6?ease(p*1.38):ease((1-p)*1.38));
  const px=720/view;

  const focus=i===6||i===7?1:0;
  const pan=clamp(Math.log(view/(wide*.39))/Math.log(1/.39));
  const ox=360-mix(focus,.5,pan)*dist*px*cos(angle),oy=590-mix(focus,.5,pan)*dist*px*sin(angle);
  const ex=ox+dist*px*cos(angle),ey=oy+dist*px*sin(angle);
  const sx=ox-1222000*px*cos(angle),sy=oy-1222000*px*sin(angle);
  if(sx>-800&&sy<1680)space(sx,sy,58232*px);
  if(ox>-100&&oy<1330){
   const r=2575*px;
   circle(ox,oy,r*1.13,'#804558');disc(ox,oy,r,'#f5b75d','#d86645');
   if(r>26){
    oval(ox-r*.15,oy-r*.21,.67*r,r*.086,'#ffdb8a');
    oval(ox+r*.1,oy+r*.29,.66*r,r*.122,'#e88851')
   }
   if(i===3||i===4){
    const ax=ox+(r+122)*cos(-.61-.45*u),ay=oy+(r+122)*sin(-.61-.45*u);
    guide(ax,ay,-.15+p*.22);target(ox,oy,p);
    c.setLineDash([3,12]);line(sun,4,[ax,ay+30],[ox,oy]);c.setLineDash([]);
    label('TITAN',ox,oy+Math.max(92,r+70),30,cream);
    if(i===4){circle(ox,oy,Math.min(1100,1222000*px),ring,2);label('1.5 billion km',360,336,32,cream)}
    if(i===3)label('TO EARTH',519,302,26,sun);
   }
  }
  if(ex<960&&ey>-200)earth(ex,ey,6371*px);
  if(view>1.1e9){
   c.setLineDash([4,13]);line(mist,4,[ox,oy],[ex,ey]);c.setLineDash([]);
   target(ex,ey,p);target(ox,oy,1-p);
   label('EARTH',Math.min(ex,593),Math.max(ey-84,262),26,cream);
   if(i!==4)label('TITAN',Math.max(ox,113),Math.min(oy+99,931),26,cream)
  }
  if(i===5||i===8){
   const v=i===5?p:1-p,x=mix(ox,ex,v),y=mix(oy,ey,v);
   circle(x,y,27,ring);circle(x,y,17,sun);circle(x,y,8,cream);
   label(Math.round(v*1500)+' M km',360,298,32,sun);
   guide(360,877,(v-.5)*.4)
  }
  if(i===6||i===7){
   const r=6371*px;
   for(let k=0;k<3;k++)circle(ex,ey,r+26+k*24+56*(i===6?1-u:u),sun,3);
   label(i===6?'83 min 23 s':'REPLY SENT',360,956,40,cream);
   guide(158,286,.12*sin(p*tau))
  }
 }
 const reading=['TITAN  /  SATURN VI','CH₄   +   C₂H₆','RADIO  /  TX','TARGET   EARTH','1.5 BILLION KM','299,792 KM/S','SIGNAL RECEIVED','RADIO  /  TX','2 h 46 min 47 s','DRIFT  /  ALERT','AUTO NAV'][i];
 label(reading,360,1031,39,sun,'center','monospace');
 const span=view?(view>=1e6?(view/1e6).toFixed(1)+' M':Math.round(view).toLocaleString('en-US'))+' KM':'TITAN LINK';
 label(span,42,1200,20,mist,'left');
 label(view?'FIELD OF VIEW':'SURFACE',42,1169,16,mist,'left');
 line(mist,3,[265,1191],[657,1191]);
 for(let k=0;k<=10;k++)circle(265+k*39.2,1191,5,cream);
 circle(265+clamp(Math.log(Math.max(view,9200)/9200)/Math.log(2.15e9/9200))*392,1191,11,sun)
})
