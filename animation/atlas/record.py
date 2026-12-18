"""Generate one complete narration per short, with history recovery."""
from pathlib import Path
import os, re, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from animation.vibi import BASE, Vibi
from animation.vibi_secret import api_key

def main():
    os.environ['VIBI_API_KEY']=api_key()
    v=Vibi()
    if os.getenv('ONLY')=='check':
        balance=float(v.request(BASE+'/v1/auth/me')['credit_balance'])
        print('::notice::Estimated batch coverage', 'full' if balance>=66000 else 'partial' if balance>42000 else 'low')
        return
    voices=v.request(BASE+'/v1/default-voices?page_size=100')
    bella=next(x for x in (voices.get('voices') or voices['voice_list'])
               if re.match('Bella - Professional.*Bright.*Warm', x.get('name') or x.get('voice_name') or ''))
    v.voice=bella.get('voice_id') or bella['id']
    assert re.fullmatch('[a-zA-Z0-9_-]+',v.voice)
    tasks=[]
    for page in range(1,4):
        result=v.request(BASE+f'/v1/history?page={page}&page_size=30')
        tasks.extend(result['tasks'])
        if not result.get('has_more'):
            break
    folder=Path('tracks')
    folder.mkdir(exist_ok=True)
    def record(line):
        num,title,uz,tags,icons,*lines=line.split('|')
        if os.getenv('ONLY') and num not in os.environ['ONLY'].split():
            return True
        assert len(lines)==5 and num.isdigit()
        text='What if '+title+'? '+' '.join(lines)
        prior=next((item for item in tasks if item.get('text')==text and item.get('voice_id',v.voice)==v.voice),None)
        try:
            if prior:
                for _ in range(60):
                    info=v.request(BASE+'/v1/history/'+quote(str(prior['id']),safe=''))
                    if info['status'] in ('done','completed'):
                        audio=v.request(info['result']['audio_url'],audio=True)
                        break
                    if info['status'] in ('failed','error','cancelled'):
                        prior=None
                        break
                    time.sleep(3)
                else:
                    raise TimeoutError()
            if not prior:
                audio=v.speak(text,language='en').read_bytes()
            (folder/f'{num}.mp3').write_bytes(audio)
            print('::notice::Ready '+num,flush=True)
            return True
        except Exception as exc:
            status=re.search(r'HTTP \d+',str(exc))
            print('::error::Episode '+num+' '+(status.group() if status else type(exc).__name__),flush=True)
            return False
    pack=int(os.environ['PACK'])
    scripts=Path(__file__).with_name(f'{pack}.txt').read_text().splitlines()
    with ThreadPoolExecutor(max_workers=2) as pool:
        if not all(list(pool.map(record,scripts))):
            raise SystemExit(1)

if __name__=='__main__':
    main()
