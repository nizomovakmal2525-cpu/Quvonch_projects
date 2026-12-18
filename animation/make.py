"""Turn a JSON storyboard into a standalone narrated vertical MP4."""
import argparse
import json
from bisect import bisect_right
from pathlib import Path
import subprocess
import tempfile
import wave

import cairocffi as ca
import art
from sound import Narrator, mix

FPS = 24


def render(script, output, recordings=None, vibi=False):
    doc = json.loads(script.read_text(encoding='utf8'))
    if output.resolve().parent == Path(__file__).resolve().parents[1]/'docs':
        output=output.parent.parent/'.studio'/output.name
    output.parent.mkdir(exist_ok=True,parents=True)
    if output.exists():
        raise FileExistsError(output)
    if recordings and vibi:
        raise ValueError('Select one voice source')
    for kind, title, text in doc['scenes']:
        if kind not in art.KINDS or not text.strip():
            raise ValueError(f'Invalid scene: {kind}')
    if vibi:
        from vibi import Vibi
        client = Vibi()
    voice = Narrator(doc['voice'], doc['rate'])
    timeline, parts, total = [], [], 0
    for i, (kind, title, text) in enumerate(doc['scenes'], 1):
        audio = recordings / f'{i:02}.wav' if recordings else None
        if vibi:
            audio = client.speak(text, language=doc["voice"].split("-")[0])
        samples, starts = voice.speak(text, audio)
        frames = int(len(samples)*FPS/voice.hz) + 4
        parts.append((total/FPS, kind, samples))
        timeline.append((kind, title, text.split(), starts, frames))
        total += frames
    print(f'{len(parts)} scenes, {total/FPS:.2f}s', flush=True)
    surface = ca.ImageSurface(ca.FORMAT_RGB24, 720, 1280)
    with tempfile.TemporaryDirectory() as tmp:
        track = Path(tmp)/'mix.wav'
        with wave.open(str(track), 'wb') as wav:
            wav.setparams((1,2,voice.hz,0,'NONE',''))
            wav.writeframes(mix(parts,voice.hz,total,FPS))
        cmd = ['ffmpeg','-v','error','-nostdin','-n','-f','rawvideo','-pix_fmt','bgr0',
               '-s','720x1280','-r',str(FPS),'-i','pipe:0','-i',str(track),
               '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
               '-c:a','aac','-b:a','96k','-ar','44100','-movflags','+faststart',str(output)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
            for kind,title,words,starts,frames in timeline:
                for j in range(frames):
                    t = j/FPS
                    index = max(0,bisect_right(starts,t)-1)
                    art.draw(surface,kind,title,words,index,j/(frames-1),t,doc["voice"])
                    encoder.stdin.write(surface.get_data())
        if encoder.returncode:
            raise RuntimeError('FFmpeg failed')
    if output.resolve().parent == Path(__file__).resolve().parents[1]/'.studio':
        from library import register
        register(output, doc)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('script',type=Path)
    parser.add_argument('output',type=Path)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--recordings',type=Path)
    source.add_argument('--vibi',action='store_true',help='Paid ElevenLabs narration via Vibi')
    args = parser.parse_args()
    render(args.script,args.output,args.recordings,args.vibi)
