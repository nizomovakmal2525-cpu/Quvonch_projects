"""Smoke test the deployed research panel using only disposable queue keys."""
import base64
import gzip
import json
import sys
import time
import traceback
from pathlib import Path
from live_sync import profile, notice, sync_playwright

sys.path.append(str(Path(__file__).resolve().parents[1]/'youtube'))
from film_store import crypt

def fixture(p,sync,guest=False):
    now=int(time.time())
    cid='UC'+'b'*22
    video='abcabcdabcd'
    row=dict(id=video,title='What If Gravity Stopped?',at=now-6000,seconds=45,channel=cid,views=5000,
             likes=100,comments=5,speed=400,category='Fizika',score=84,history=[[now-3600,4600],[now,5000]])
    c=dict(id=cid,name='Test Science',subs=200,count=15,total=7700,history=[[now,200,7700,15]],
           average=5000,n=1,leading='Fizika')
    ideas=[dict(title=f'What If {name} Disappeared?',uz='Agar '+name,hook='Imagine '+name) for name in
           'Gravity Clouds Shoes Friction Mirrors Time Paper Trees Music Mountains'.split()]
    data=dict(own='mine',updated=now,channels={cid:c,'mine':dict(c,id='mine',name='My Studio')},
              videos={video:row},reports={},favorites=[],following={},
              results={'ideas:'+video:dict(at=now,kind='ideas',ref=video,ideas=ideas)})
    path=('view/' if guest else '')+'rivals.bin'
    blob=base64.b64encode(crypt(sync,path,gzip.compress(json.dumps(data).encode()),guest))
    p.route('**/films-v2/'+path+'*',lambda route:route.fulfill(body=blob,headers={'Access-Control-Allow-Origin':'*'}))
    p.locator('.rivalOpen:visible').first.click()
    p.wait_for_selector('.rvMetrics',timeout=55000)
    assert p.locator('.rvNav button').count()==10
    assert p.evaluate("document.querySelector('.rv').scrollWidth<=document.querySelector('.rv').clientWidth")

def test(b):
    p=profile(b,1280)
    sync=p.evaluate('studio.sync')
    fixture(p,sync)
    p.click('[data-tab=viral]')
    p.select_option('#rvPeriod','24')
    p.select_option('#rvSort','speed')
    p.get_by_text('☆ Saqlash',exact=True).click()
    p.wait_for_selector('.rv:not([aria-busy])')
    p.click('[data-tab=stars]')
    assert p.locator('.rv article').count()==1
    p.click('[data-tab=tracked]')
    p.fill('#rivals form input','https://www.youtube.com/@science/videos')
    p.click('#rivals form button')
    p.wait_for_selector('.rv:not([aria-busy])')
    assert '@science' in p.inner_text('.rvMain')
    p.click('[data-tab=compare]')
    assert 'My Studio' in p.inner_text('.rv table')
    p.click('[data-tab=ideas]')
    assert p.locator('.rvIdea').count()==10
    p.on('dialog',lambda d:d.accept())
    p.get_by_text('10 ta video yaratish',exact=True).click()
    p.wait_for_selector('#production .filmItem',timeout=85000)
    assert p.locator('.filmItem').count()==10
    notice('Chrome: competitor filters, follow, favorite, comparison and 10 review drafts OK')
    g=profile(b,390,True)
    fixture(g,sync,True)
    for key in ['ideas','analysis','tracked','viral','channels','compare','daily']:
        g.click(f'[data-tab={key}]')
        assert not g.locator('.rvMain .rvAI,.rvMain form,.rvIdea button').count()
    notice('Mobile guest could view results but could not request analysis or create videos')

if __name__=='__main__':
    with sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome') as b:
            try:
                test(b)
            except Exception as e:
                line=[f for f in traceback.extract_tb(e.__traceback__) if f.filename==__file__][-1]
                print(f'::error::{type(e).__name__} at {line.lineno} {line.line}')
                raise
