const white='#effaff',faint='#91b9dc',ink='#183a70',gold='#ffcc79',paperBlue=paper('#1c4179',19);
function type(str,x,y,s=24,col=white,align='left'){
 label(str,x,y,s,col,align,'monospace',500,590)
}
function arrow(x,y,angle,len,col=gold){
 local(x,y,angle,()=>{
  line(col,4,[0,0],[len,0]);line(col,4,[len-17,-9],[len,0],[len-17,9])
 })
}
function hash(x,y,w,h){
 rect(x,y,w,h,ink);box(x,y,w,h,white,3);
 for(let j=0;j<w+h;j+=12)line(faint,1,[x+Math.max(0,j-h),y+Math.min(j,h)],[x+Math.min(w,j),y+Math.max(0,j-w)])
}
function note(x,y,endX,endY,n){
 line(white,1.6,[x,y],[endX,endY]);circle(x,y,4,white);circle(endX,endY,23,ink);circle(endX,endY,23,white,2);
 type(n,endX,endY+8,23,white,'center')
}
function car(x,y){
 local(x,y,0,()=>{
  hash(-137,-145,274,18);hash(-137,126,274,18);
  rect(-119,-125,238,250,ink);box(-119,-125,238,250,white,3);
  box(-94,-104,188,230,white);box(-88,-98,176,224,faint);
  line(white,2,[0,-98],[0,125]);line(faint,2,[4,-98],[4,125]);
  for(const d of [-1,1]){
   for(const y of [-108,109]){circle(d*133,y,12,white,3);circle(d*133,y,5,faint,2)}
   for(let j=0;j<4;j++)line(faint,2,[d*21,-47+j*12],[d*64,-47+j*12])
  }
  box(99,0,15,42,white,1);circle(106,10,3,gold);circle(106,25,3,white)
 })
}
function wheel(x,y,p,r,spread,stop){
 local(x,y,0,()=>{
  circle(0,0,r,ink);
  for(const q of [1,.95,.82,.24,.19])circle(0,0,r*q,white,q===1?4:2);
  local(0,0,p*tau,()=>{
   for(let a=0;a<6;a++)local(0,0,tau*a/6,()=>{
    for(const d of [-1,1])line(faint,2,[.24*r,d*r*.057],[.81*r,d*r*.086]);
    circle(.9*r,0,.028*r,white,2)
   });
   for(const d of [-1,1]){
    const xx=r*(.42+.52*spread)*d;
    line(white,7,[0,-d*r*.27],[xx,0]);circle(xx,0,r*.13,gold);circle(xx,0,r*.06,ink);
    circle(0,-d*r*.27,6,white)
   }
  });
  circle(0,0,.086*r,white,3);
  if(stop)hash(-42,-r-22,84,32)
 })
}
return draw((i,p,u)=>{
 c.drawImage(paperBlue,0,0);
 for(let j=0;j<30;j++)line('#2c5085',1,[32,38+j*40],[688,38+j*40]);
 for(let j=0;j<17;j++)line('#2c5085',1,[40+j*40,36],[40+j*40,1232]);
 box(29,33,662,1202,white);box(36,40,648,1188,faint,1);
 line(faint,2,[36,126],[684,126]);type('LIFT   /   SAFETY SYSTEM',58,92,29);
 type('FIG. '+String(i+1).padStart(2,'0'),660,92,24,gold,'right');
 type(['CABLE FAILURE','FREE FALL','SECONDARY LOOP','SPEED GOVERNOR','FLYWEIGHTS','ROPE CLAMP','TRIP LEVER','STEEL WEDGES','BRAKING FORCE','FRICTION HEAT','PASSIVE BRAKE'][i],360,199,52,white,'center');
 c.save();c.beginPath();c.rect(40,236,640,701);c.clip();
 const zoom=1+.085*u;c.translate(360,600);c.scale(zoom,zoom);c.translate(-360,-600);
 if(i<3||i===10){
  const y=i===0?460+u*45:i===1?435+300*p*p:i===2?513+150*p:510+178*(1-(1-p)**4);
  for(const x of [136,444])hash(x,228,18,725);
  for(let j=0;j<9;j++){
   const ty=254+86*j;
   line(faint,2,[68,ty],[124,ty]);type(String(8-j),63,ty-9,15,faint);
   if(j%3===0)hash(68,ty,70,11)
  }
  if(i<2){
   for(let j=-1;j<2;j++){
    const x=299+j*24,d=ease((p-.2)*3);
    line(white,4,[x,224],[x+9*j*d,284-d*70]);
    line(white,4,[x+13*j*d,283+d*25+y-460],[x,y-145])
   }
   if(!i){for(let k=0;k<10;k++)local(299,284,k*tau/10,()=>line(gold,4,[26+25*u,0],[30+57*u,0]))}
  }
  car(299,y);
  if(i>=2){
   for(const x of [504,628])line(gold,3,[x,314],[x,848]);
   wheel(566,314,p*1.4,62,.46,false);wheel(566,848,p*1.4,62,.32,false);
   line(white,5,[426,y],[504,y]);circle(504,y,8,gold);
   note(504,461,582,425,'B');
   if(i===10){
    for(const x of [161,436])rect(x-9,y+100,18,54,gold);
    type('LOCKED',298,899,32,gold,'center')
   }
  }else{
   arrow(552,420,Math.PI/2,100+190*u);note(444,716,559,789,'A')
  }
 }else if(i<6){
  const q=i===5?Math.min(p*2,1):p;
  for(const x of [172,548])line(gold,5,[x,553],[x,951]);
  wheel(360,553,i===4?p*p*1.65:q,188,i===3?.14:i===4?u:1,i===5&&p>.5);
  hash(238,299,244,23);line(white,3,[360,323],[360,357]);
  if(i===5){
   hash(578-24*ease((p-.25)*4),760,65,92);hash(439+39*ease((p-.25)*4),760,64,92);
   arrow(386,805,0,45);note(548,828,611,894,'D')
  }else{
   note(247,411,148,329,'C');arrow(110,675,-Math.PI/2,90+u*115);
   for(const d of [-1,1])arrow(360+d*31,823,d===1?0:Math.PI,78+85*u)
  }
 }else if(i===6){
  hash(516,220,30,740);line(gold,6,[476,235],[476,929]);
  hash(90,407+196*u,262,52);const y=430+196*u;
  const yy=531;line(white,17,[126,2*y-yy],[301,y],[476,yy]);
  for(const x of [126,301,476]){const dy=x===126?2*y-yy:x===301?y:yy;circle(x,dy,19,ink);circle(x,dy,17,white,4);circle(x,dy,7,gold)}
  arrow(413,708,-Math.PI/2,102+45*u);arrow(214,684,Math.PI/2,95+45*u);note(301,y,370,340,'E')
 }else{
  const d=i===7?u:i===8?.85+.15*u:1;
  hash(319,231,82,714);
  for(const side of [-1,1])local(360,605,0,()=>{
   c.scale(side,1);
   const x=44+44*(1-d),y=99*(1-d);
   line(white,6,[226,-265],[226,246],[142,246],[107,-230],[225,-230]);
   line(faint,2,[211,-202],[211,218],[155,218],[123,-202],[211,-202]);
   c.beginPath();c.moveTo(x,-184+y);c.lineTo(x+32,-184+y);c.lineTo(x+67,156+y);c.lineTo(x,156+y);c.closePath();fill('#396999');stroke(white,4);
   for(let j=0;j<11;j++)line(faint,2,[x+7,-155+j*27+y],[x+24+j*3,-172+j*27+y]);
   arrow(176,20,Math.PI,53+69*d);
   if(i===9){
    line(gold,9,[43,-160],[43,149]);
    for(let j=0;j<7;j++){const start=-158+j*46;line(gold,3,[55,start],[65+18*p,start-13],[81,start-6],[94+20*p,start-21])}
   }else arrow(88,293,-Math.PI/2,62+63*u)
  });
  note(404,445,525,301,'F')
 }
 c.restore();
 box(50,958,620,94,white,2);line(faint,2,[164,958],[164,1052]);
 type('REV A',107,1015,23,white,'center');
 type(['LIFT ROPES','GUIDE RAILS','GOVERNOR ROPE','RPM SENSOR','OUTWARD MOTION','OVERSPEED','RELATIVE MOTION','UPWARD TRAVEL','RAIL CONTACT','MOTION → HEAT','NO POWER NEEDED'][i],184,1018,29,gold);
 line(white,3,[53,1180],[53+612*(i+p)/11,1180]);type('Q  /  MECHANICAL DRAWING',56,1214,19,faint)
})
