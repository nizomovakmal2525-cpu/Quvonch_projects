const green='#55ffa6',hot='#dffff2',dull='#37b982',mint='#9afece',pi=Math.PI;
function text(str,x,y,size=24,col=green,align='left'){
 label(str,x,y,size,col,align,'monospace',500)
}
function beam(x,y,r=5){
 c.shadowBlur=18;circle(x,y,r*1.5,green);circle(x,y,r,hot);c.shadowBlur=5
}
function trace(y,fn,p,amp=80){
 const pos=52+616*p;
 for(const [alpha,width,blur] of [[.42,6,12],[1,2,4]]){
  c.shadowBlur=blur;c.lineWidth=width;c.beginPath();
  for(let j=0;j<=308;j++){
   const x=52+j*2;
   c.lineTo(x,y-amp*fn(x))
  }
  c.globalAlpha=alpha;stroke(green,width);
 }
 beam(pos,y-amp*fn(pos),3)
}
function speaker(x,dir,t){
 local(x,332,0,()=>{
  c.scale(dir,1);
  line(green,3,[-22,-22],[-5,-22],[30,-52],[30,52],[-5,22],[-22,22],[-22,-22]);
  for(let k=0;k<4;k++){
   let q=(k+t)%4;c.globalAlpha=1-q/4;c.beginPath();c.arc(14,0,44+q*44,-.59,.59);stroke(green,3)
  }
 })
}
return draw((i,p,u)=>{
 rect(0,0,720,1280,'#020c07');
 for(let x=8;x<720;x+=8)for(let y=12;y<1240;y+=8){
  if((x-360)%64===0||(y-604)%64===0)rect(x,y,1.5,1.5,'#174830')
 }
 c.shadowColor='#0aff82';c.shadowBlur=5;
 const phase=i<4?0:i===4?pi*u:i<7?pi:i===7?pi+.72*pi*u:i===8?1.72*pi-.4*sin(tau*p):pi;
 const ratio=i===0?0:i===1?u:1;
 const phi=p*tau*2,cycles=i===3?2.5-1.5*u:i===6?1.3+2*u:2.5;
 const a=x=>sin((x-52)/616*tau*cycles-phi),b=x=>ratio*sin((x-52)/616*tau*cycles-phi+phase);
 const sum=x=>a(x)+b(x);
 const amplitude=Math.sqrt(Math.max(0,1+ratio*ratio+2*ratio*cos(phase)));
 text('CH 1   ·   440 Hz',44,76);text('● RUN   '+(cycles/4.4).toFixed(2)+' ms/div',676,76,22,green,'right');
 text(['ONE TONE','SECOND SOURCE','IN PHASE','DOUBLE PEAK','SHIFT BY ½','OPPOSITE PHASE','ZERO AT THE MIC','STEP ASIDE','PATH DIFFERENCE','ANTI-NOISE','QUIET ZONE'][i],360,164,49,hot,'center');
 if(i<9){
  speaker(105,1,p*8);if(i>0)speaker(615,-1,p*8+phase/tau);
  const x=i===7?360+96*u:i===8?456-16*sin(tau*p):360;
  box(x-12,306,24,50,mint,3);line(mint,3,[x,356],[x,395],[x-24,395],[x+24,395]);
  beam(x,306,3);
  if(i===6||i===7)circle(360,332,42+6*cos(tau*p),green,1.5);
 }else{
  local(360,332,0,()=>{
   c.scale(1+u*.18,1+u*.18);
   c.beginPath();c.arc(0,0,100,-pi,0);stroke(mint,5);
   for(const d of [-1,1]){
    box(d*90-16,-8,32,78,mint,3);circle(d*60,28,19+sin(tau*p*3)*5,green,2);beam(d*60,28,3);
   }
   c.beginPath();c.arc(0,5,64,0,tau);stroke(dull,2)
  })
 }
 text('A',36,511);text('B',36,682);text('Σ',36,893,32,hot);
 for(const y of [506,676,886])line(dull,1,[52,y],[668,y]);
 trace(506,a,p,60);trace(676,b,p,60);trace(886,sum,p,59);
 if(i===3){line(mint,2,[534,768],[552,768],[552,1004],[534,1004]);text('+6.02 dB',668,730,22,hot,'right')}
 text('Δφ '+Math.round(phase*180/pi)+'°',46,1042,26);
 text('PEAK '+amplitude.toFixed(2)+' A',674,1042,26,hot,'right');
 text('P(t) = A(t) + B(t)',42,1204,26,mint);
 text(String(i+1).padStart(2,'0')+' / 11',674,1204,23,dull,'right');
 line(green,2,[42,1232],[42+636*(i+p)/11,1232])
})
