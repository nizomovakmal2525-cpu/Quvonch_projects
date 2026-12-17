"""Fit recorded narration to a Shorts time window before caption alignment."""
import subprocess
import wave
from pathlib import Path
import sys

def fit(source, target):
    files = sorted(source.glob('*.wav'))
    if len(files) != 8:
        raise ValueError('Expected eight recordings')
    duration = 0
    for path in files:
        with wave.open(str(path)) as wav:
            duration += wav.getnframes()/wav.getframerate()
    # make.py includes four frames of breathing room per shot, rounded down.
    total = duration + len(files)*3.5/24
    tempo = duration / (max(51.5,min(total,57.8))-len(files)*3.5/24)
    print(source.name, round(total,2), round(tempo,3),flush=True)
    target.mkdir(parents=True,exist_ok=True)
    for path in files:
        out = target/path.name
        if abs(tempo-1)<.0001:
            out.write_bytes(path.read_bytes())
        else:
            subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(path),
                            '-af',f'atempo={tempo}',str(out)], check=True)

if __name__=='__main__':
    fit(Path(sys.argv[1]),Path(sys.argv[2]))
