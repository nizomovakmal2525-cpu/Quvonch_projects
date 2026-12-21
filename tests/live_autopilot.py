"""Verify signed control delivery using disposable credentials only."""
import base64
import gzip
import json
from pathlib import Path
import subprocess
import sys

from live_sync import profile, notice, sync_playwright

sys.path.append(str(Path(__file__).resolve().parents[1]/'youtube'))
from film_store import crypt
from autopilot import DEFAULT


def open_panel(page,sync,guest=False):
    path=('view/' if guest else '')+'index.bin'
    config={k:DEFAULT[k] for k in ('enabled','start','count','target','mode')} if guest else DEFAULT
    data=dict(rows=[],jobs={},pilot=dict(config=config,stock=37,created=2,uploaded=3,pending=0))
    blob=base64.b64encode(crypt(sync,path,gzip.compress(json.dumps(data).encode()),guest))
    page.route('**/films-v2/'+path+'*',lambda r:r.fulfill(body=blob,headers={'Access-Control-Allow-Origin':'*'}))
    page.locator('.pilotOpen:visible').first.click()
    page.wait_for_selector('.pilotMetrics')
    assert page.evaluate('document.querySelector(".pilot").scrollWidth<=document.querySelector(".pilot").clientWidth')
    assert '37' in page.inner_text('.pilotMetrics')


def check(browser):
    page=profile(browser,1280)
    sync=page.evaluate('studio.sync')
    open_panel(page,sync)
    page.select_option('.pilot select[name=engine]','opAuto')
    page.select_option('.pilot select[name=format]','mix')
    page.select_option('.pilot select[name=mode]','manual')
    page.locator('.pilotList input').first.check()
    page.fill('[name=monthly]','50001')
    assert not page.locator('[name=monthly]').evaluate('el=>el.checkValidity()')
    page.fill('[name=monthly]','49000')
    page.click('.pilotSave')
    page.wait_for_selector('.pilotNote:has-text("yuborildi")',timeout=45000)
    c=json.loads(subprocess.check_output(['node','youtube/pilot_commands.mjs'],input=sync,text=True,timeout=35))
    assert c['engine']=='opAuto' and c['monthly']==49000 and not c['enabled'] and c['format']=='mix' and c['mode']=='manual' and len(c['manual'])==1
    notice('Autopilot Chrome to worker sync and monthly limit OK with disposable profile')
    phone=profile(browser,390,True)
    open_panel(phone,sync,True)
    assert not phone.locator('.pilot input,.pilot select,.pilotSave').count()
    assert 'kredit' not in phone.inner_text('.pilot').lower()
    notice('Autopilot mobile guest read only, costs hidden')


if __name__=='__main__':
    with sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome') as browser:
            check(browser)
