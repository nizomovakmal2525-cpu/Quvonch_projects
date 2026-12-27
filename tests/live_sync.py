"""Exercise the deployed library with disposable profiles and a fresh pairing key."""
import json
import os
from fixture import account
from urllib.parse import urlsplit

password, files = account()
from playwright.sync_api import sync_playwright

URL = 'https://nizomovakmal2525-cpu.github.io/Quvonch_projects/library/'
accepted = set()
received = set()


def notice(message):
    print('::notice::' + message)
    if 'GITHUB_STEP_SUMMARY' in os.environ:
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as out:
            print('- ' + message, file=out)


def observe(ws):
    def frame(payload):
        data = json.loads(payload)
        if data[0] == 'OK' and data[2] is True:
            accepted.add(ws.url)
        if data[0] == 'EVENT':
            received.add(ws.url)
    ws.on('framereceived', frame)


def profile(browser, width, viewer=False):
    page = browser.new_page(viewport={'width': width, 'height': 850})
    page.on('websocket', observe)
    page.set_default_timeout(25000)
    def fixture(route):
        path=urlsplit(route.request.url).path.split('/Quvonch_projects/')[1]
        route.fulfill(body=files[path],content_type='application/octet-stream')
    page.route('**/account.json',fixture)
    page.route('**/vault/**',fixture)
    page.goto(URL,wait_until='domcontentloaded')
    page.wait_for_selector('#user:enabled')
    page.fill('#user','guest' if viewer else 'fixture')
    page.fill('#password',password+'-viewer' if viewer else password)
    page.click('#enter')
    try:
        page.wait_for_selector('#sync[data-status=ok]')
    except Exception:
        notice('Profile failure: '+page.evaluate('''() => JSON.stringify({
          studio:!!window.studio, login:!!document.querySelector('#login'),
          authError:!!document.querySelector('#msg')?.textContent,
          sync:document.querySelector('#sync')?.dataset.status
        })'''))
        raise
    return page


def expect_marks(page, uploaded, saved):
    page.wait_for_function('''([u,s]) => {
      const ids=k=>JSON.parse(localStorage.getItem('quvonch.'+k+'.v1')||'[]');
      return JSON.stringify(ids('uploaded'))===JSON.stringify(u)
        && JSON.stringify(ids('saved'))===JSON.stringify(s)
        && Number(document.querySelector('#doneCount').textContent)===u.length
        && Number(document.querySelector('#stars').textContent)===s.length;
    }''', arg=[uploaded, saved])
    page.wait_for_selector('#sync[data-status=ok]')


def check(browser):
    guest=browser.new_page()
    guest.goto(URL)
    guest.wait_for_selector('#login')
    # Verify the actual deployed inventory before installing the test account.
    import hashlib
    manifest=guest.request.get(URL+'../vault/index.json?check='+os.environ.get('GITHUB_RUN_ID','0')).json()
    for n in range(16,23):
        group='catalog/'+str(n)
        assert group in manifest['groups'],group
        for name in [group,f'Quvonch-{n}-What-If.zip']:
            ident=hashlib.sha256(name.encode()).hexdigest()
            assert ident in manifest
            response=guest.request.get(URL+'../vault/'+ident+'.bin?v='+manifest[ident])
            assert response.ok and len(response.body())>396,name
    notice('Encrypted catalog and ZIP data available for all seven packs 16 through 22')
    for path in ['catalog.json','../tezlik.mp4','../Quvonch-15-What-If.zip']:
        assert guest.request.get(URL+path).status==404
    guest.close()
    notice('Login required and legacy media URLs unavailable')
    desktop = profile(browser, 1280)
    desktop.wait_for_selector('.groupTitle')
    assert desktop.locator('.groupTitle').count()==2
    desktop.click('#chooseTopic')
    desktop.locator('.topicOption').filter(has_text='Kosmos va sayyoralar').click()
    assert desktop.locator('.row').count()==2
    desktop.click('#home')
    desktop.click('#save')
    first = desktop.evaluate('decodeURIComponent(location.hash.slice(1))')
    expect_marks(desktop, [], [first])
    notice('Desktop received an acknowledgement from a public relay')
    phone = profile(browser, 390)
    phone.bring_to_front()
    expect_marks(phone, [], [first])
    notice('Phone received the existing desktop bookmark')
    phone.click('#done')
    expect_marks(desktop, [first], [first])
    notice('Phone upload check reached desktop')
    viewer=profile(browser,1280,viewer=True)
    viewer.wait_for_function("document.querySelector('#doneCount').textContent==='1'")
    viewer.click('#uploaded')
    assert viewer.locator('#autoOpen').is_visible() and viewer.locator('#autoSwitch').count()==0
    assert viewer.is_checked('#done') and viewer.is_disabled('#done')
    assert viewer.locator('.check input:enabled, #mp4, #zip').count()==0
    assert viewer.evaluate("async () => new TextDecoder().decode(await studio.read('test0.mp4'))")=='preview'
    assert viewer.get_attribute('#player','controlslist')=='nodownload'
    viewer.evaluate("document.querySelector('#done').dispatchEvent(new Event('change'))")
    viewer.click('#save')
    viewer.wait_for_selector('#sync[data-status=ok]')
    assert viewer.evaluate("localStorage.getItem('quvonch.uploaded.v1')===null")
    assert desktop.locator('#mp4').count()==1 and desktop.is_enabled('#done')
    desktop.click('#uploaded')
    assert desktop.locator('.groupTitle').count()==1
    assert 'Kosmos va sayyoralar' in desktop.locator('.groupTitle').inner_text()
    notice('Category filter and uploaded group verified after phone sync')
    desktop.click('#done')
    expect_marks(phone, [], [first])
    viewer.wait_for_function("document.querySelector('#doneCount').textContent==='0'")

    notice('Guest saw owner changes, received preview only and had no upload or video download controls')
    notice('Desktop uncheck reached phone')
    second = phone.evaluate('decodeURIComponent(location.hash.slice(1))')
    assert second and second != first
    phone.click('#done')
    expect_marks(desktop, [second], [first])
    desktop.close()
    phone.close()
    fresh = profile(browser, 1280)
    expect_marks(fresh, [second], [first])
    fresh.click('#uploaded')
    assert fresh.is_checked('#done')
    assert fresh.evaluate('decodeURIComponent(location.hash.slice(1))') == second
    assert accepted and received
    notice('Fresh profile restored correct upload and bookmark after both peers closed')
    # Only the disposable account created in fixture.py can sign these test events.
    fresh.evaluate('''async () => {
      const controller=await (await import('./automation.js?v=4')).controller(studio.sync);
      await controller.set(true,null);
    }''')
    fresh.click('#autoOpen')
    fresh.wait_for_selector('#autoSwitch[aria-checked=true]:enabled')
    assert fresh.input_value('#dailyTime')=='04:00' and fresh.input_value('#dailyCount')=='10'
    fresh.set_default_timeout(65000)
    fresh.fill('#dailyCount','3')
    fresh.fill('#dailyTime','17:28')
    fresh.click('#saveSchedule')
    fresh.wait_for_function("document.querySelector('#autoSummary').textContent.includes('17:28')")
    fresh.wait_for_timeout(4000)
    fresh.click('#autoSwitch')
    fresh.wait_for_selector('#autoSwitch[aria-checked=false]:enabled')
    viewer.click('#autoOpen')
    viewer.wait_for_function("document.querySelector('#autoLabel').textContent.includes('o‘chirilgan')")
    assert viewer.locator('#automation a,#autoSwitch,#autoSettings,#saveSchedule').count()==0
    assert viewer.inner_text('#autoSummary')=='17:28 · Toshkent · Kuniga 3 tagacha'
    assert viewer.evaluate("""async () => {
      const ctrl=await (await import('./automation.js?v=4')).controller(studio.sync, studio.reader)
      return !ctrl.set
    }""")
    mobile=profile(browser,390)
    mobile.click('#autoOpen')
    mobile.wait_for_selector('#autoSwitch[aria-checked=false]:enabled')
    assert mobile.input_value('#dailyTime')=='17:28'
    mobile.set_default_timeout(65000)
    mobile.fill('#dailyCount','6')
    mobile.fill('#dailyTime','00:07')
    mobile.click('#saveSchedule')
    mobile.wait_for_function("document.querySelector('#autoSummary').textContent.includes('00:07')")
    mobile.wait_for_timeout(4000)
    mobile.click('#autoSwitch')
    mobile.wait_for_selector('#autoSwitch[aria-checked=true]:enabled')
    fresh.click('#autoRefresh')
    fresh.wait_for_selector('#autoSwitch[aria-checked=true]:enabled')
    viewer.click('#autoRefresh')
    viewer.wait_for_function("document.querySelector('#autoLabel').textContent.includes('yoqilgan')")
    assert viewer.inner_text('#autoSummary')=='00:07 · Toshkent · Kuniga 6 tagacha'
    assert fresh.input_value('#dailyTime')=='00:07' and fresh.input_value('#dailyCount')=='6'
    notice('Daily count and time synced from desktop and phone. Guest had no editable fields.')
    # New fixture-only ideas must be readable on other devices without granting write access.
    fresh.keyboard.press('Escape')
    viewer.keyboard.press('Escape')
    mobile.keyboard.press('Escape')
    fresh.click('.tools .ideaOpen')
    fresh.wait_for_selector('#ideaEngine')
    assert fresh.input_value('#ideaEngine')=='gemini'
    # This random fixture signing key is never accepted by the production worker.
    fresh.wait_for_selector('#ideaRefresh:enabled')
    fresh.fill('#ideaCount','1')
    fresh.click('#ideaGenerate')
    fresh.wait_for_selector('#ideaJob:has-text("Navbatda")')
    assert fresh.is_disabled('#ideaGenerate')
    fresh.select_option('#ideaEngine','local')
    fresh.fill('#ideaCount','2')
    fresh.click('#ideaGenerate')
    fresh.wait_for_function("document.querySelector('#ideaNotice').textContent.includes('yangi g‘oya saqlandi')")
    fresh.locator('#ideaList article').first.get_by_text('Tasdiqlash',exact=True).click()
    fresh.wait_for_selector('#ideaList article:has-text("Navbatga qo‘shish")')
    for page in [viewer,mobile]:
        page.locator('.ideaOpen:visible').first.click()
        page.wait_for_selector('#ideaList article')
        page.locator('#ideaTabs button').nth(2).click()
        page.wait_for_selector('#ideaList article')
    assert viewer.locator('#ideaForm,#ideaList button,#ideaJob').count()==0
    mobile.wait_for_selector('#ideaJob:has-text("Navbatda")')
    notice('Gemini request synced between owner devices and remained hidden from guest')
    assert mobile.locator('#ideaList button').count()>0
    assert viewer.inner_text('#ideaList h3')==fresh.inner_text('#ideaList h3')
    notice('Owner created and approved ideas. Mobile and read-only guest received the same idea.')
    viewer.close()
    notice('Owner paused on desktop and resumed on mobile. Guest saw both states without write access.')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        try:
            check(browser)
        except Exception as exc:
            import traceback
            line = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename==__file__][-1]
            print(f'::error::Sync test {type(exc).__name__} at line {line.lineno} {line.line}')
            for ctx in browser.contexts:
                for page in ctx.pages:
                    if page.locator('#ideas').is_visible():
                        print('::warning::'+' '.join(page.inner_text(k) for k in ('#ideaState','#ideaNotice')))
                    if page.locator('#automation').is_visible():
                        print('::warning::'+page.locator('#automation').inner_text()[:200].replace('\n',' '))
            raise
        finally:
            notice('Acknowledged by ' + (', '.join(sorted(accepted)) or 'none'))
            notice('Events received from ' + (', '.join(sorted(received)) or 'none'))
            browser.close()
