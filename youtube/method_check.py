"""Offline drawing container + Gemini integration probe, no library writes or voice service."""
import tempfile
import subprocess
from pathlib import Path
from animation import methods, film

s=dict(style='op40',ratio='16:9',quality=720,seconds=15,language='uz',fps=24,
       subtitles=False,music=False,effects=False)
p=dict(script='A red circle rolls across the yellow plane.\nA black triangle balances on a rising blue square.\nA grid splits into rotating rings.',
       scenes=[dict(label=x) for x in ['Roll','Balance','Split']])
methods.build()
print('::notice::Drawing container built',flush=True)
import os
os.environ['METHOD_TEST']='1'
list(methods.frames([dict(code='return (ctx)=>ctx.fillRect(0,0,w,h)')],[],s,[dict(group=0,index=0)]))
print('::notice::Canvas probe passed',flush=True)
programs=methods.prepare(p,s)
print('::notice::Guide and preview audit passed',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    src=folder/'test.wav'
    subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','sine=frequency=440:duration=5',str(src)],check=True)
    out=methods.render(folder,src,s,p,programs,lambda i:None)
    film.verify(out,s)
print('::notice::Bauhaus test MP4 verified, synthetic audio only')
