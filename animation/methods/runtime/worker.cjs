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
      window.frame=({index,group,p,t,caption,beat})=>{
        ctx.reset();
        // Native layouts supply their own line breaks, coordinates and current font.
        ctx.markSpeech=(lines,cx,cy,step,max,color,offset,word=beat?.index)=>{
          if(!(word>=0))return;
          for(let j=0;j<lines.length;j++){
            const line=lines[j],words=line.split(' ');
            if(word>=words.length){word-=words.length;continue}
            const len=ctx.measureText(line).width,scale=Math.min(1,max/(len||1));
            const prefix=word?words.slice(0,word).join(' ')+' ':'';
            const x=cx+(ctx.measureText(prefix).width-len/2)*scale;
            const y=cy+(j-(lines.length-1)/2)*step+offset;
            ctx.save();ctx.fillStyle=color;
            ctx.fillRect(x,y,ctx.measureText(words[word]).width*scale,Math.max(2,offset*.32));
            ctx.restore();break;
          }
        };
        ctx.save();
        const lens=beat?.lens;
        if(lens&&!lens.depth){
          const {x,y,z}=lens;
          ctx.translate(w*((1-z)/2+x),h*((1-z)/2+y));
          ctx.scale(z,z);
        }
        draws[group](ctx,index,p,t,shots[index],beat);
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
            ctx.markSpeech([caption],right-width/2,bottom-size*.38,0,width-size*.6,'#2138c8',size*.24,beat?.index%4);
          }else{
          ctx.fillStyle='rgba(0,0,0,.82)';
          ctx.fillRect((w-width)/2,h*.85-size,width,size*1.4);
          ctx.fillStyle='white';
          ctx.fillText(caption,w/2,h*.85,width-size*.5);
          ctx.markSpeech([caption],w/2,h*.85,0,width-size*.5,'#ffcf64',size*.25,beat?.index%4);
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
