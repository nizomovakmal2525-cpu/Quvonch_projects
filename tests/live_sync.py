"""Exercise the deployed library with disposable profiles and a fresh pairing key."""
import json
import os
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


def profile(browser, width):
    page = browser.new_page(viewport={'width': width, 'height': 850})
    page.on('websocket', observe)
    page.set_default_timeout(25000)
    page.goto(URL, wait_until='domcontentloaded')
    page.wait_for_selector('#save')
    assert page.inner_text('#doneCount') == '0'
    return page


def pair(page, code=None):
    page.click('#sync')
    if code:
        page.fill('#pairCode', code)
        page.click('#join')
    else:
        page.click('#createCode')
    page.wait_for_selector('#sync[data-status=ok]')
    secret = page.input_value('#secretCode')
    assert secret
    page.keyboard.press('Escape')
    return secret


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
    desktop = profile(browser, 1280)
    phone = profile(browser, 390)
    desktop.click('#save')
    first = desktop.evaluate('decodeURIComponent(location.hash.slice(1))')
    code = pair(desktop)
    notice('Desktop received an acknowledgement from a public relay')
    pair(phone, code)
    expect_marks(phone, [], [first])
    notice('Phone received the existing desktop bookmark')
    phone.click('#done')
    expect_marks(desktop, [first], [first])
    notice('Phone upload check reached desktop')
    desktop.click('#uploaded')
    desktop.click('#done')
    expect_marks(phone, [], [first])
    notice('Desktop uncheck reached phone')
    second = phone.evaluate('decodeURIComponent(location.hash.slice(1))')
    assert second and second != first
    phone.click('#done')
    expect_marks(desktop, [second], [first])
    desktop.close()
    phone.close()
    fresh = profile(browser, 1280)
    pair(fresh, code)
    expect_marks(fresh, [second], [first])
    fresh.click('#uploaded')
    assert fresh.is_checked('#done')
    assert fresh.evaluate('decodeURIComponent(location.hash.slice(1))') == second
    assert accepted and received
    notice('Fresh profile restored correct upload and bookmark after both peers closed')


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        try:
            check(browser)
        finally:
            notice('Acknowledged by ' + (', '.join(sorted(accepted)) or 'none'))
            notice('Events received from ' + (', '.join(sorted(received)) or 'none'))
            browser.close()
