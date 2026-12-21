const ink='#12193a',green='#0e9f7a',blue='#2138c8',sun='#f4e04d',white='#f8f7f3',sheet=paper(white,8);
function pizza(x,y,r,col,a=0,crust=0){
 local(x,y,a,()=>{
  circle(0,0,r,col);
  if(crust)circle(0,0,r-crust,white);
  for(let k=0;k<8;k++){
   const b=k*tau/8;
   line(white,2,[0,0],[r*cos(b),r*sin(b)]);
   if(!crust)circle(.68*r*cos(b+tau/16),.68*r*sin(b+tau/16),r*.083,sun)
  }
 })
}
function dim(x,y,r,text){
 line(ink,2,[x-r,y],[x+r,y]);for(const a of [-r,r])line(ink,2,[x+a,y-9],[x+a,y+9]);
 label(text,x,y+45,33,ink)
}
return draw((i,p,u)=>{
 c.drawImage(sheet,0,0);
 for(let j=0;j<13;j++)line('#d4d8e6',1,[40+j*54,260],[40+j*54,280+660*ease(p*5)]);
 for(let j=0;j<14;j++)line('#d4d8e6',1,[40,260+j*54],[40+648*ease(p*5),260+j*54]);
 rect(0,0,720,16,blue);rect(46,57,38,38,sun);circle(84,76,19,green);
 label('AREA LAB     /     '+String(i+1).padStart(2,'0'),122,90,24,ink,'left','monospace');
 const h1=['TWO OR ONE?','THE LINEUP','SAME DEAL','THE TRAP','SLICE IT','REARRANGE','TWO DIRECTIONS','WIDTH','AREA','THE WINNER','LESS CRUST'][i];
 label(h1,42,209-16*ease(p*4),76,ink,'left');
 const a=p*.46;
 if(i<=3||i>=9){
  const gap=i===3?u*32:0,shift=i===0?130*(1-u):0;
  pizza(213-shift,410,114,green,a,i===10?14:0);
  pizza(507+shift,410,114,green,-a,i===10?14:0);
  pizza(360,754+shift-gap,171,blue,-a,i===10?14:0);
  if(i===1||i===3){dim(213,280,114,'');dim(507,280,114,'');dim(360,951-gap,171,'');
    label(i===3?'12 + 12 = 24″':'12″      ×      2',360,565,33,ink)}
  if(i===2){for(const x of [213,507,360]){const y=x===360?754:410;circle(x,y,44+6*sin(tau*p),sun);label('$',x,y+18,51,ink)}}
  if(i===9){circle(546,760,74+13*u,sun);label('+12.5%',546,774,34,ink)}
  if(i===10){label('24π',360,421,31,ink);label('18π',360,771,44,ink)}
 }else if(i<=5){
  const n=16,r=186,angle=tau/n,dx=r*sin(angle/2),v=i===5?u:0;
  for(let j=0;j<n;j++){
    const b=j*angle-Math.PI/2,d=i===4?u*49:49,flip=j%2;
    const x=mix(360+d*cos(b),360+(j-7.5)*dx,v),y=mix(595+d*sin(b),595+(flip?1:-1)*r/2,v);
    let to=flip?-Math.PI/2:Math.PI/2;
    to+=Math.round((b-to)/tau)*tau;
    local(x,y,mix(b,to,v),()=>{c.beginPath();c.moveTo(0,0);c.arc(0,0,r,-angle/2,angle/2);c.closePath();fill(flip?green:blue);stroke(white,2)})
  }
  if(i===5)dim(360,790,dx*8*u,'π × radius');
 }else{
  const r=150+75*u;
  circle(360,590,r,blue);circle(360,590,150,green);
  if(i===6){box(360-r,590-r,r*2,r*2,ink,3);rect(360-r,590-r,r*2,10,sun);rect(360-r,590-r,10,r*2,sun)}
  line(white,4,[360,590],[360+r,590]);circle(360,590,8,sun);
  label(i===8?(r*r/22500).toFixed(2)+'×':(r/150).toFixed(2)+'×',360,555,61,white);
  dim(360,886,r,(12*r/150).toFixed(1)+'″')
 }
 rect(0,987,720,293,blue);
 label(['PIZZA MATH','18″  ×  1','EQUAL PRICE','LENGTH ≠ AREA','16 WEDGES','SAME AREA','A = πr²','18 ÷ 12 = 1.5','1.5² = 2.25','2.25 > 2','25% LESS EDGE'][i],360,1050,45,white);
 rect(0,1214,720*(i+p)/11,13,sun)
})
