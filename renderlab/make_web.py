"""Build the private workstation agent using the five original narration pairs."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import tempfile,sys
from make_exp import build,windows_launcher

def stage():
    return Path('saturn_scene.py').read_text().split('def group(')[0]+Path('stage_scene.py').read_text()+Path('max_scene.py').read_text()

def package(src,path):
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp)/'base.zip'
        build(src,base)
        with ZipFile(base) as z,ZipFile(path,'w',ZIP_DEFLATED) as out:
            for file in z.namelist():
                data=z.read(file)
                if file=='Start.cmd':
                    data=data.replace(b'4.9.9.6 Ultra RTX Max',b'4.9.9.9 Cloud + Local Bridge').replace(b'-u expeditions.py',b'-u agent.py').replace(b'5 x 7200 kadr. Ultra RTX Max.',b'Web Pro agent.')
                out.writestr(file,data)
            out.writestr('stage_scene.py',stage())
            for file in ('web_queue.py','web_worker.py','engine_test.py','bridge.py'):out.write(file)
if __name__=='__main__':
    src,path,exe=map(Path,sys.argv[1:])
    package(src,path)
    windows_launcher(path,exe)
