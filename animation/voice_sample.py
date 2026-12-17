"""Produce one fixed sample or recover it from Vibi history."""
import os
import re
import shutil
from urllib.parse import quote
from animation.vibi_secret import api_key
from animation.vibi import Vibi, BASE

TEXT = 'Assalomu alaykum! Quvonch studiyasiga xush kelibsiz.'


def main():
    os.environ['VIBI_API_KEY'] = api_key()
    client = Vibi()
    history = client.request(BASE+'/v1/history?page=1&page_size=20')
    for task in history['tasks']:
        if task.get('text') != TEXT:
            continue
        print('::notice::Reusing previous task')
        info = client.request(BASE+'/v1/history/'+quote(str(task['id']),safe=''))
        if info.get('status') not in ('done','completed'):
            raise SystemExit('::error::Previous sample not complete')
        data = client.request(info['result']['audio_url'],audio=True)
        with open('sample.audio','wb') as f:
            f.write(data)
        return
    voices = client.request(BASE+'/v1/default-voices?page_size=100')
    items = voices.get('voices') or voices.get('voice_list') or []
    options = {v.get('name') or v.get('voice_name'):v.get('voice_id') or v.get('id') for v in items}
    for name in ['Rachel','Sarah','Alice','Matilda','Jessica','Laura','Lily','Bella','Brian','George'] + list(options):
        if re.fullmatch('[a-zA-Z0-9_-]+',str(options.get(name) or '')):
            client.voice=options[name]
            print('::notice::Voice '+re.sub('[^a-zA-Z -]','',str(name))[:35])
            break
    else:
        raise SystemExit('::error::No default voice')
    models = client.request(BASE+'/v1/models')
    selected = next(m for m in models if m['model_id']==client.model)
    languages = selected.get('languages') or client.request(BASE+'/v1/languages')
    import json
    data = json.dumps(languages).lower()
    for code in ('uz','uzb','auto','tr','tur','en','eng'):
        if '"'+code+'"' in data:
            print('::notice::Available '+code)
    code = next((lang for lang in ('uzb','auto','tr','tur') if '"'+lang+'"' in data), 'tr')
    print('::notice::Submitting sample with '+code)
    audio = client.speak(TEXT,language=code)
    shutil.copyfile(audio,'sample.audio')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        reason = str(exc) if re.fullmatch('Vibi HTTP [0-9]{3}',str(exc)) else type(exc).__name__
        raise SystemExit('::error::Sample failure '+reason) from None
