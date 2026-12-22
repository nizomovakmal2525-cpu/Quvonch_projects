// Only run inside the disposable offline container. No Node bindings in the page.
const {chromium}=require('playwright');
const {once}=require('events');
const fs=require('fs');
async function main(){
  const chunks=[];
  for await(const chunk of process.stdin)chunks.push(chunk);
  const job=JSON.parse(Buffer.concat(chunks).toString());
  const browser=await chromium.launch({args:['--enable-unsafe-swiftshader']});
  try {
    const page=await browser.newPage({serviceWorkers:'block'});
    await page.route('**/*',r=>r.abort());
    await page.addScriptTag({path:'/app/node_modules/three/build/three.min.js'});
    await page.evaluate(({programs,w,h,shots})=>{
      const canvas=document.createElement('canvas');
      canvas.width=w;canvas.height=h;
      const ctx=canvas.getContext('2d',{alpha:false});
      const draws=programs.map(({code,design})=>new Function('THREE','w','h','shots','design','"use strict";\n'+code)(window.THREE,w,h,shots,design));
      window.frame=({index,group,p,t,caption})=>{
        ctx.reset();
        ctx.save();
        draws[group](ctx,index,p,t,shots[index]);
        ctx.restore();
        if(caption){
          const size=Math.min(w,h)*.048;
          ctx.font='bold '+size+'px sans-serif';
          ctx.textAlign='center';
          const width=Math.min(w*.9,ctx.measureText(caption).width+size);
          if(programs[group].design?.style==='op40'){
            const right=w-size*.5,bottom=h-size*.6;
            ctx.fillStyle='#f8f7f3';
            ctx.fillRect(right-width,bottom-size*1.4,width,size*1.4);
            ctx.fillStyle='#2138c8';
            ctx.fillRect(right-width,bottom-size*1.4,size*.2,size*1.4);
            ctx.fillStyle='#12193a';
            ctx.fillText(caption,right-width/2,bottom-size*.38,width-size*.6);
          }else{
          ctx.fillStyle='rgba(0,0,0,.82)';
          ctx.fillRect((w-width)/2,h*.85-size,width,size*1.4);
          ctx.fillStyle='white';
          ctx.fillText(caption,w/2,h*.85,width-size*.5);
          }
        }
        return canvas.toDataURL('image/jpeg',.93).split(',')[1];
      };
    },{...job,frames:null});
    for(const frame of job.frames){
      const data=Buffer.from(await page.evaluate(f=>window.frame(f),frame),'base64');
      if(!data.length||data.length>8000000)throw Error();
      const size=Buffer.alloc(4);
      size.writeUInt32BE(data.length);
      if(!process.stdout.write(Buffer.concat([size,data])))await once(process.stdout,'drain');
    }
  }finally{await browser.close();}
}
main().catch(e=>{process.stderr.write(String(e.message).slice(0,300));process.exit(1);});
