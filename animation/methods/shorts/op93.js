// False-colour reconstruction of a hand's contact patch, observed from above.
const palette=['#090819','#2c1077','#73109b','#bf1c7f','#ed4d38','#ff9827','#ffeb56','#ffffee'];
const fg='#fff7e7',dark='#0e0e19',lime='#73ffc4';
const LUT=Array.from({length:256},(_,i)=>{
 const pos=6.999*i/255,j=Math.floor(pos);
 return [1,3,5].map(k=>Math.round(mix(...[j,j+1].map(n=>parseInt(palette[n].slice(k,k+2),16)),pos-j)))
});
function screen(){
 const cv=document.createElement('canvas');cv.width=240;cv.height=320;return cv
}
const raw=screen(),blur=screen(),video=screen();
const a=raw.getContext('2d'),b=blur.getContext('2d',{willReadFrequently:true}),v=video.getContext('2d');
function palm(ctx,x,y,scale,color,wrist){
 ctx.save();ctx.translate(x,y);ctx.scale(scale,scale);ctx.rotate(-.14);
 ctx.fillStyle=ctx.strokeStyle=color;ctx.lineCap='round';
 ctx.beginPath();ctx.ellipse(0,12,40,47,0,0,tau);ctx.fill();
 for(const [x0,y0,x1,y1,r] of [[-30,16,-62,-22,19],[-27,-13,-35,-87,17],[-9,-20,-10,-101,18],[10,-18,14,-92,17],[28,-9,39,-70,14]]){
  ctx.beginPath();ctx.moveTo(x0,y0);ctx.lineTo(x1,y1);ctx.lineWidth=r;ctx.stroke()
 }
 if(wrist){ctx.beginPath();ctx.moveTo(0,35);ctx.lineTo(8,225);ctx.lineWidth=56;ctx.stroke()}
 ctx.restore()
}
const wood=paper('#895535',27);
function chair(metal){
 rect(0,120,720,960,'#201621');
 c.save();c.beginPath();c.roundRect(34,216,652,728,58);c.clip();
 if(metal)rect(34,216,652,728,'#80818a');
 else{
  c.drawImage(wood,0,0);
  for(let k=0;k<175;k++){
   c.beginPath();
   for(let y=180;y<1000;y+=10)c.lineTo(720*noise(k)+4*sin(y/43+k)+12*sin(y/122),y);
   stroke(k%2?'#ffe1b222':'#18060133',.6+noise(k)*2)
  }
  for(let x=160;x<680;x+=130)line('#362023',4,[x,212],[x,951])
 }
 c.restore()
}
function mono(s,x,y,n=23,col=fg,align='left'){label(s,x,y,n,col,align,'monospace',600)}
return draw((i,p,u)=>{
 const metal=i>=7&&i<10,zoom=[1,1,1.05+.25*u,1.2+.15*u,1.55+.42*u,1.35-.35*u,1,1,1,1+.22*u,1][i];
 const time=[0,0,1,2,3,4+u*11,15+u*65,u*4,1,2+u*9,2+p*6][i];
 const cut=i===0?720:i===1?720*(1-u):i===7?720*(1-u):0;
 const cx=117,cy=i===4?238+u*34:182;
 a.clearRect(0,0,240,320);palm(a,cx,cy,zoom,'white',false);
 b.clearRect(0,0,240,320);
 const spread=Math.sqrt(time*(metal?75:.85)+1.6)*zoom;
 b.filter='blur('+spread+'px)';b.drawImage(raw,0,0);b.filter='none';
 const pixels=b.getImageData(0,0,240,320),d=pixels.data;
 const sampleX=117+Math.round(24*sin(tau*p)),sampleY=cy+6;
 let reading=0,peak=0;
 for(let k=0;k<76800;k++){
  const x=k%240,y=Math.floor(k/240);
  const m=metal||(i===10&&x>=120);
  const base=(x<12||x>226||y<32||y>274)?18.4:20.1+.18*sin(x*.55+y*.03);
  const T=base+(.93+.07*cos(.11*x+.04*y))*(m?4.1:10)*Math.exp(-time/(m?4:36))*d[4*k+3]/255;
  peak=Math.max(peak,T);
  if(x===sampleX&&y===sampleY)reading=T;
  const index=Math.round(255*clamp((T-17+noise(k+p)*.35-.175+.12*cos(x*45))/14));
  const col=LUT[index];d[4*k]=col[0];d[4*k+1]=col[1];d[4*k+2]=col[2];d[4*k+3]=255
 }
 v.putImageData(pixels,0,0);
 rect(0,0,720,1280,dark);c.drawImage(video,0,120,720,960);
 if(cut){
  c.save();c.beginPath();c.rect(0,120,cut,960);c.clip();chair(metal);
  if(!i)local(0,120,0,()=>{c.scale(3,3);palm(c,cx,cy+230*ease((p-.57)*2.45),1,'#d89a76',true)});
  c.restore();line(fg,3,[cut,120],[cut,1060])
 }
 if(i===10){line(fg,2,[360,180],[360,915]);mono('WOOD',110,253);mono('METAL',430,253)}
 if(i>0){
  for(let j=0;j<256;j++)rect(650,785-2*j,16,2,'rgb('+LUT[j].join(',')+')');
  mono('31°',680,258,20,fg,'right');mono('17°',680,819,20,fg,'right');
  const x=sampleX*3,y=sampleY*3+120;
  line(fg,2,[x-23,y],[x+23,y]);line(fg,2,[x,y-23],[x,y+23]);circle(x,y,14,fg,2);
  line(fg,1,[x+12,y+12],[x+73,y+57]);rect(x+44,y+57,138,40,dark);mono(reading.toFixed(1)+' °C',x+54,y+86);
  box(82,233,537,675,'#ffffff99',1.5);
  if(i===4||i===6)box(120,290+u*154,203,125,lime,3)
 }
 mono('● REC    '+(i===0?'RGB':'IR  /  SIM'),33,74,27,lime);
 mono('00:'+String(i*5+Math.floor(5*p)).padStart(2,'0')+'.'+String(Math.floor(500*p)%100).padStart(2,'0'),679,74,26,fg,'right');
 rect(0,938,720,342,dark);
 mono(['CONTACT   '+Math.min(10,Math.floor(p*18))+' s','VISIBLE  /  IR','THERMAL PRINT','HEAT TRANSFER','FINGER GAPS','DIFFUSION','COOLING','ALUMINUM','SAME START','FAST TRANSFER','WOOD  vs  METAL'][i],34,995,32);
 mono(i?'MAX  '+peak.toFixed(1)+' °C':'WOOD',680,995,23,lime,'right');
 mono('SURFACE STUDY    /    '+String(i+1).padStart(2,'0'),34,1200,22);
 for(let j=0;j<11;j++)rect(34+59*j,1230,53,5,i>=j?lime:'#343345')
})
