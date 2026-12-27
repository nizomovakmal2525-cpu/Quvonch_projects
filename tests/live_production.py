"""A disposable Chrome order must reach the regular queue reader without manual forwarding."""
import json
import subprocess
import time
import traceback
from live_sync import profile, notice, sync_playwright, accepted

def received(sync,topic):
    result=subprocess.run(['node','youtube/film_commands.mjs'],input=json.dumps(dict(sync=sync)),
        text=True,capture_output=True,timeout=50,check=True)
    return [c for c in json.loads(result.stdout) if c.get('topic')==topic]

def check(browser):
    p=profile(browser,1280)
    p.click('.tools .methodsOpen')
    assert p.locator('.methodGrid article').count()==77
    p.select_option('.methodTools select','studio')
    assert p.locator('.methodGrid article:visible').count()==10
    assert p.locator('.newsEditions').count()==5
    p.fill('.methodTools input','Bauhaus')
    assert p.locator('.methodGrid article:visible').count()==1
    p.click('.methodGrid article:visible .methodMedia button')
    p.wait_for_function("document.querySelector('.methodMedia video')?.readyState>=2",timeout=35000)
    p.click('.methodGrid article:visible .filmPrimary')
    assert p.input_value('#production [name=style]')=='op40'
    notice('77 methods, Bauhaus search, source video playback and style selection passed')
    p.wait_for_selector('#production:not([aria-busy])',timeout=50000)
    sync=p.evaluate('studio.sync')
    topic='What If the Moon Were a Perfect Mirror?'
    p.click('#filmLong')
    assert p.input_value('#production [name=seconds]')=='180'
    assert p.input_value('#production [name=ratio]')=='16:9'
    p.click('#lookCards [data-key=scale]')
    p.wait_for_function("document.getElementById('lookDemo').currentTime>0")
    p.click('#filmShort')
    p.select_option('#production [name=style]','op12')
    assert 'Shahar eskizi' in p.inner_text('#lookCaption') and p.is_visible('#directorInfo')
    p.select_option('#production [name=style]','op11')
    assert 'Impasto' in p.inner_text('#lookCaption') and p.is_visible('#directorInfo')
    p.select_option('#production [name=style]','op10')
    assert 'Akvarel' in p.inner_text('#lookCaption') and p.is_visible('#directorInfo')
    p.select_option('#production [name=style]','op09')
    assert 'Rasmli kitob' in p.inner_text('#lookCaption') and p.is_visible('#directorInfo')
    p.select_option('#production [name=style]','op08')
    assert 'QV News' in p.inner_text('#lookCaption') and p.is_visible('#directorInfo')
    p.select_option('#production [name=style]','op40')
    assert p.is_visible('#directorInfo')
    p.click('[data-go="#storyPanel"]')
    p.select_option('#production [name=story]','mystery')
    assert 'dalil' in p.inner_text('#storyGuide')
    p.select_option('#production [name=mode]','script')
    assert p.is_disabled('#production [name=story]')
    p.select_option('#production [name=mode]','topic')
    assert p.is_enabled('#production [name=story]')
    p.fill('#production [name=topic]',topic)
    p.click('#filmCreate')
    p.wait_for_selector('.filmItem',timeout=40000)
    notice('Chrome submitted the creation form. '+p.inner_text('.filmNotice'))
    for _ in range(3):
        orders=received(sync,topic)
        if orders:
            break
        time.sleep(3)
    assert len(orders)==1 and orders[0]['settings']['review'] and orders[0]['settings']['publish']=='library'
    assert orders[0]['settings']['style']=='op40'
    assert orders[0]['settings']['story']=='mystery'
    notice('Server independently read and verified exactly one signed request with review enabled')
    offline_topic='What If Gravity Stopped for One Minute?'
    p.fill('#production [name=topic]',offline_topic)
    p.context.set_offline(True)
    p.click('#filmCreate')
    p.wait_for_selector('.filmNotice:has-text("qurilmada saqlandi")',timeout=35000)
    p.click('#filmClose')
    p.context.set_offline(False)
    for _ in range(6):
        p.wait_for_timeout(3000)
        recovered=received(sync,offline_topic)
        if recovered:
            break
    assert len(recovered)==1 and recovered[0]['action']=='start'
    notice('Offline order delivered exactly once after reconnect with panel closed')
    p.close()
    mobile=profile(browser,390)
    mobile.locator('.filmOpen:visible').first.click()
    mobile.locator('.filmItem').filter(has_text=topic).wait_for(timeout=45000)
    assert topic in mobile.inner_text('#filmQueue')
    mobile.locator('.filmItem').filter(has_text=topic).get_by_text('Bekor qilish',exact=True).click()
    mobile.wait_for_selector('#production:not([aria-busy])',timeout=40000)
    for _ in range(3):
        orders=received(sync,topic)
        if len(orders)==1 and orders[0]['action']=='cancel':
            break
        time.sleep(3)
    assert len(orders)==1 and orders[0]['action']=='cancel'
    notice('Fresh phone profile restored the job and the worker received cancellation')
    guest=profile(browser,390,True)
    guest.locator('.filmOpen:visible').first.click()
    assert guest.locator('#filmCreate,.filmTen:visible,#production form').count()==0
    notice('Read-only controls verified. No generation or charges.')

if __name__=='__main__':
    with sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome') as browser:
            try:
                check(browser)
            except Exception as e:
                line=[f for f in traceback.extract_tb(e.__traceback__) if f.filename==__file__][-1]
                print(f'::error::{type(e).__name__} at {line.lineno} {line.line}')
                raise
            finally:
                notice('Acknowledgments '+str(len(accepted)))
