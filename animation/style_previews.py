"""Build the five silent 3-second picker previews without Vibi or AI keys."""
import subprocess
from pathlib import Path
import cairocffi as ca
import art
from atlas import movie
from animation import styles

def build(root):
    root.mkdir(exist_ok=True)
    for style,j in zip(styles.COLORS,[0,4,1,2,3]):
        surface=ca.ImageSurface(ca.FORMAT_RGB24,360,360)
        with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s','360x360',
              '-r','20','-i','pipe:0','-an','-pix_fmt','yuv420p','-c:v','libvpx-vp9','-crf','29','-b:v','0',
              str(root/(style+'.webm'))],stdin=subprocess.PIPE) as proc:
            for n in range(60):
                movie.context(surface)
                art.pen.scale(.55,.55)
                art.pen.translate(-33,-320)
                styles.draw(style,{},j,n/20,n/60,720,1280,True)
                proc.stdin.write(surface.get_data())
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(style)

if __name__=='__main__':
    build(Path('docs/library/style-clips'))
