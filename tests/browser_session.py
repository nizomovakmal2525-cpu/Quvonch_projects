"""Exercise cross-tab sign-in with disposable accounts, locally or on Pages."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlsplit
import functools
import sys

from fixture import account
from playwright.sync_api import sync_playwright


def check(browser, root):
    password, files = account()
    ctx = browser.new_context()
    ctx.set_default_timeout(16000)

    def fixture(route):
        name = urlsplit(route.request.url).path.removeprefix(urlsplit(root).path)
        route.fulfill(body=files[name], content_type='application/octet-stream')

    # Keep the real sign-in script, worker and navigation. No live account or relay.
    ctx.route('**/account.json', fixture)
    ctx.route('**/vault/**', fixture)
    ctx.route('**/app.js*', lambda r: r.fulfill(body=''))
    url = root+'library/'
    for guest in [False, True]:
        a = ctx.new_page()
        a.goto(url)
        a.fill('#user', 'guest' if guest else 'fixture')
        a.fill('#password', password+'-viewer' if guest else password)
        a.click('#enter')
        a.wait_for_function('!!window.studio')
        print('::notice::First tab unlocked')
        b = ctx.new_page()
        b.goto(url+'#test2.mp4')
        b.wait_for_function('!!window.studio')
        assert b.evaluate('!!window.studio.reader') == guest
        assert b.url.endswith('#test2.mp4')
        print('::notice::Second tab unlocked with correct role and video')
        b.evaluate("document.querySelector('#exit').click()")
        for page in [a, b]:
            page.wait_for_selector('#login')
            page.wait_for_selector('#enter:enabled')
            page.close()
        print('::notice::Signed out both tabs')
    ctx.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        if '--live' in sys.argv:
            with pw.chromium.launch(channel='chrome') as browser:
                check(browser, 'https://nizomovakmal2525-cpu.github.io/Quvonch_projects/')
        else:
            handler = functools.partial(SimpleHTTPRequestHandler, directory='docs')
            server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
            Thread(target=server.serve_forever, daemon=True).start()
            with pw.chromium.launch(executable_path='/usr/bin/chromium') as browser:
                check(browser, f'http://127.0.0.1:{server.server_port}/')
