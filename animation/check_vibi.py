"""Read-only check for the fixed voice sample. Do not log account data."""
from vibi_secret import api_key
import requests

TEXT='Assalomu alaykum! Quvonch studiyasiga xush kelibsiz.'
key=api_key()

def check(path):
    try:
        r=requests.get('https://api.vibi.pro/v1/'+path,headers={'xi-api-key':key},timeout=20,allow_redirects=False)
        print('::notice::'+path.split('?')[0]+' HTTP '+str(r.status_code))
        if r.ok:
            return r.json()
    except requests.RequestException as exc:
        print('::warning::'+type(exc).__name__)
    return {}

if not check('auth/me'):
    raise SystemExit(1)
history=check('history?page=1&page_size=20')
if 'tasks' not in history:
    raise SystemExit(1)
matches=[task for task in history['tasks'] if task.get('text')==TEXT]
if not matches:
    print('::notice::No matching sample')
for task in matches[:1]:
    status=task.get('status')
    if status in ['completed','failed','pending','processing','done','error']:
        print('::notice::Sample '+status)
    msg=str(task.get('error','')).lower()
    for word in ['voice','credit','model','language','invalid','provider','rate','limit']:
        if word in msg:
            print('::notice::Error category '+word)

voices=check('default-voices?page_size=100')
items=voices.get('voices') or voices.get('voice_list') or []
print('::notice::Rachel listed '+str(any(v.get('voice_id')=='21m00Tcm4TlvDq8ikWAM' for v in items)))
if history['tasks']:
    first=history['tasks'][0]
    print('::notice::Text field present '+str(bool(first.get('text'))))
    print('::notice::Latest matches length '+str(first.get('characters_used')==len(TEXT)))
