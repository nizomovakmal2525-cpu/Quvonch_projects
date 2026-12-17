"""Render each English scene once, matching the voice used in the sample."""
import json
import os
from pathlib import Path
import re
import argparse
import subprocess
import time
from urllib.parse import quote

from animation.voice_sample import TEXT
from animation.vibi import Vibi, BASE
from animation.vibi_secret import api_key


def run(episode="time"):
    os.environ['VIBI_API_KEY'] = api_key()
    client = Vibi()
    history = []
    for page in range(1,5):
        data = client.request(BASE+f'/v1/history?page={page}&page_size=30')
        history.extend(data['tasks'])
        if not data.get('has_more'):
            break
    voices = client.request(BASE+'/v1/default-voices?page_size=100')
    bella = next(v for v in (voices.get('voices') or voices.get('voice_list'))
                 if (v.get('name') or v.get('voice_name')) == 'Bella - Professional, Bright, Warm'
                 or re.fullmatch(r'Bella - Professional.*Bright.*Warm.*', v.get('name') or v.get('voice_name') or ''))
    client.voice = bella.get('voice_id') or bella['id']
    sample = next((v for v in history if v.get('text') == TEXT), {})
    if sample.get('voice_id') and sample['voice_id'] != client.voice:
        client.voice = sample['voice_id']
    if not re.fullmatch('[a-zA-Z0-9_-]+', client.voice):
        raise ValueError('Voice identifier')
    print('::notice::Bella selected',flush=True)
    doc = json.loads(Path(f'animation/{episode}-en.json').read_text())
    output = Path('voice-en')
    output.mkdir(exist_ok=True)
    for i,(_,_,text) in enumerate(doc['scenes'],1):
        path = output / f'{i:02}.wav'
        prior = next((v for v in history if v.get('text') == text and
                      v.get('voice_id',client.voice) == client.voice),None)
        if prior:
            for _ in range(30):
                info = client.request(BASE+'/v1/history/'+quote(str(prior['id']),safe=''))
                if info.get('status') in ('failed','error','cancelled'):
                    prior = None
                    break
                if info.get('status') in ('completed','done'):
                    raw = client.request(info['result']['audio_url'],audio=True)
                    break
                time.sleep(3)
            else:
                raise TimeoutError('::error::Previous narration still pending')
        if not prior:
            raw = client.speak(text,language='en').read_bytes()
        subprocess.run(['ffmpeg','-v','error','-i','pipe:0','-ac','1','-ar','44100',
                        '-map_metadata','-1',str(path)],input=raw,check=True)
        print(f'::notice::Scene {i} ready',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--episode',default='time',choices='time speed moon yer quyosh okean chaqmoq chumoli blackhole rings mars echo eclipse meteor gravity aurora rainbow orbit tides venus tunnel snow popcorn iceberg windows siren volcano compass bubble'.split())
    try:
        run(parser.parse_args().episode)
    except Exception as exc:
        print(f'::error::Narration stopped ({type(exc).__name__})',flush=True)
        raise
