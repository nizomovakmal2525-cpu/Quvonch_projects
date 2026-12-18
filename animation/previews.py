"""Generate guest-only viewing copies. Never use original video bytes as fallback."""
import hashlib, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor


def render(source):
    with tempfile.TemporaryDirectory() as directory:
        out=directory+'/preview.mp4'
        subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-threads','1','-i',str(source),
           '-filter_threads','1','-vf',"fps=18,scale=360:-2,drawtext=text='Quvonch Studio  /  Preview':fontsize=13:fontcolor=white@0.85:box=1:boxcolor=black@0.42:boxborderw=5:x=w-tw-14:y=h*0.72",
           '-map','0:v:0','-map','0:a:0?','-map_metadata','-1','-c:v','libx264','-threads','1',
           '-preset','veryfast','-crf','26','-maxrate','128k','-bufsize','180k','-pix_fmt','yuv420p',
           '-c:a','aac','-ac','1','-b:a','40k','-movflags','+faststart',out],check=True,
           env={**os.environ,'XDG_CACHE_HOME':directory})
        with open(out,'rb') as f:
            return f.read()


def publish_previews(rows, source, index, put, folder):
    def convert(name):
        digest=hashlib.sha256((source/name).read_bytes()).hexdigest()
        ident=hashlib.sha256(name.encode()).hexdigest()
        key='preview:'+ident
        if index.get(key)==digest and ident in index and (folder/(ident+'.bin')).exists():
            return
        put(name,render(source/name))
        index[key]=digest
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(convert,dict.fromkeys(r['src'] for r in rows)))
