"""Run from the repository root with Playwright and Chromium, using disposable accounts."""
from fixture import account
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import functools,urllib.parse
password,files=account()
class Server(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  path=urllib.parse.urlparse(self.path).path.lstrip('/')
  if path in files:
   self.send_response(200); self.end_headers();self.wfile.write(files[path]);return
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Server,directory='docs'))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/library/'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
 ctx=browser.new_context()
 ctx.set_default_timeout(5500)
 ctx.route('**/app.js*',lambda r:r.fulfill(body=''))
 for guest in [False,True]:
  a=ctx.new_page()
  a.goto(url)
  a.fill('#user','guest' if guest else 'fixture')
  a.fill('#password',password+('-viewer' if guest else ''))
  a.click('#enter')
  a.wait_for_function('!!window.studio')
  b=ctx.new_page()
  b.goto(url+'#test2.mp4')
  b.wait_for_function('!!window.studio')
  assert b.evaluate('!!window.studio.reader')==guest
  assert b.url.endswith('#test2.mp4')
  b.evaluate("document.body.insertAdjacentHTML('beforeend','<button id=leave>Leave</button>');document.querySelector('#leave').click()")
  for p in [a,b]:
   p.wait_for_selector('#login')
   p.wait_for_timeout(500)
   assert p.locator('#enter:enabled').count()==1
   p.close()
  print('guest' if guest else 'owner','OK')
