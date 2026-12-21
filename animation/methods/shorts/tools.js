// Original portrait artwork in 720 x 1280 design coordinates.
const tau=2*Math.PI, sin=Math.sin, cos=Math.cos, clamp=x=>Math.min(1,Math.max(0,x)),
  ease=x=>clamp(x)**2*(3-2*clamp(x)),mix=(a,b,u)=>a+(b-a)*u;
let c;
function fill(color){c.fillStyle=color;c.fill()}
function stroke(color,size=2){c.strokeStyle=color;c.lineWidth=size;c.stroke()}
function rect(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function box(x,y,w,h,color,size=2){c.beginPath();c.rect(x,y,w,h);stroke(color,size)}
function line(color,size,...points){
  c.beginPath();c.moveTo(...points[0]);for(const pt of points.slice(1))c.lineTo(...pt);stroke(color,size)
}
function circle(x,y,r,color,width=0){
  c.beginPath();c.arc(x,y,r,0,tau);width?stroke(color,width):fill(color)
}
function label(text,x,y,size,color,align='center',font='sans-serif',weight=700,max=640){
  c.fillStyle=color;c.font=weight+' '+size+'px '+font;c.textAlign=align;c.fillText(text,x,y,max)
}
function local(x,y,a,fn){c.save();c.translate(x,y);c.rotate(a);fn();c.restore()}
function noise(n){const q=sin(n*37.941+7.23)*43859.4;return q-Math.floor(q)}
function paper(base,intensity){
  const layer=document.createElement('canvas');layer.width=720;layer.height=1280;
  const g=layer.getContext('2d');g.fillStyle=base;g.fillRect(0,0,720,1280);
  const data=g.getImageData(0,0,720,1280);
  for(let i=0;i<data.data.length;i+=4){
    const x=i/4%720,y=Math.floor(i/2880);
    const d=intensity*(noise(i)-.5+.22*sin(x/95)*cos(y/86)+.14*sin(y*.032));
    for(let k=0;k<3;k++)data.data[i+k]+=d;
  }
  g.putImageData(data,0,0);return layer;
}
function draw(fn){
  return (ctx,i,p,t,shot)=>{
    c=ctx;c.scale(w/720,h/1280);
    c.lineCap='round';c.lineJoin='round';
    fn(i,p,ease(p),shot);
  }
}
