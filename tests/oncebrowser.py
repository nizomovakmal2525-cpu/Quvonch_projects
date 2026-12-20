"""One bounded live order, using an ephemeral Chrome login without persisting the owner password."""
import base64, json, os, secrets, hashlib, time
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from playwright.sync_api import sync_playwright
from daily import SealedBox, recipient, TRANSPORT
from urllib.parse import urlsplit
import subprocess

topic='What If You Took an Elevator to the Moon?'
script="""What if you stepped into an elevator and pressed a button marked Moon? You might want to pack more than lunch. Imagine a magic elevator that follows the Moon and moves ten meters every second. That's fast enough to climb a skyscraper in under a minute. After three hours, you'd already be above the usual boundary of space. So you must be almost there, right? Look out the window. The Moon barely looks bigger. In a whole day, you've traveled just eight hundred and sixty-four kilometers. The Moon is nearly four hundred thousand kilometers away. Even without stopping, you'd spend about fourteen months in that tiny cabin. And the worst part? You just remembered your phone charger is still downstairs."""
assert len(script)<800

def orders(sync):
    result=subprocess.run(['node','youtube/film_commands.mjs'],input=json.dumps(dict(sync=sync)),
        text=True,capture_output=True,check=True,timeout=50)
    return [x for x in json.loads(result.stdout) if x.get('topic')==topic]

def session():
    auth=json.loads(os.environ.pop('YOUTUBE_OAUTH_JSON'))
    worker=json.loads(SealedBox(recipient(auth['refresh_token'],TRANSPORT)).decrypt(
        Path('youtube/worker.sealed').read_bytes()))
    from fixture import account
    password,files=account()
    entry=json.loads(files['account.json'])
    decode=base64.b64decode
    key=hashlib.pbkdf2_hmac('sha256',('fixture\0'+password).encode(),decode(entry['salt']),entry['rounds'],32)
    inner=json.loads(AESGCM(key).decrypt(decode(entry['iv']),decode(entry['wrapped']),b'studio-v1'))
    inner['sync']=worker['sync']
    iv=os.urandom(12)
    entry['wrapped']=base64.b64encode(AESGCM(key).encrypt(iv,json.dumps(inner).encode(),b'studio-v1')).decode()
    entry['iv']=base64.b64encode(iv).decode()
    files['account.json']=json.dumps(entry).encode()
    return password,files,worker['sync']

def test():
    password,account,sync=session()
    assert not orders(sync)
    url='https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/'
    with sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome') as browser:
            p=browser.new_page(viewport={'width':1350,'height':940})
            p.set_default_timeout(50000)
            def pin(route):
                if route.request.resource_type not in ('script','document'):
                    return route.continue_()
                u=urlsplit(route.request.url)
                if u.hostname!='nizomovakmal2525-cpu.github.io' or not u.path.startswith('/Quvonch_projects/'):
                    return route.abort()
                path=Path('docs',u.path.split('/Quvonch_projects/')[1])
                if path.is_dir():path=path/'index.html'
                response=route.fetch()
                if not path.is_file() or path.read_bytes()!=response.body():
                    print('::warning::Deployment mismatch '+path.name)
                    return route.abort()
                route.fulfill(response=response)
            p.route('**/*',pin)
            def fixture(r):
                path=urlsplit(r.request.url).path.split('/Quvonch_projects/')[1]
                r.fulfill(body=account[path],content_type='application/octet-stream')
            p.route('**/account.json',fixture)
            p.route('**/vault/**',fixture)
            p.goto(url)
            p.fill('#user','fixture')
            p.fill('#password',password)
            p.click('#enter')
            p.wait_for_selector('.tools .filmTen:visible')
            p.wait_for_selector('.row',state='attached')
            p.click('.tools .filmOpen')
            p.wait_for_selector('#production:not([aria-busy])')
            assert topic not in p.inner_text('#filmQueue')
            assert p.locator('.filmItem.ready').count()>=1
            p.click('#filmReset')
            p.select_option('#production [name=mode]','script')
            p.fill('#production [name=topic]',topic)
            p.fill('#production [name=script]',script)
            p.uncheck('#production [name=review]')
            assert p.input_value('#production [name=publish]')=='library'
            assert p.input_value('#production [name=count]')=='1'
            assert p.input_value('#production [name=seconds]')=='55'
            p.click('#filmCreate')
            p.locator('.filmItem').filter(has_text=topic).first.wait_for()
            print('::notice::Chrome '+p.inner_text('.filmNotice'))
            for _ in range(3):
                batch=orders(sync)
                if batch:break
                time.sleep(5)
            assert len(batch)==1 and batch[0]['settings']['publish']=='library' and batch[0]['script']==script
            print('::notice::Live site order received by Node reader without an envelope, library only')

try:
    test()
except Exception as e:
    import traceback
    line=[f for f in traceback.extract_tb(e.__traceback__) if f.filename==__file__][-1]
    raise SystemExit(f'::error::{type(e).__name__} at {line.lineno}') from None
