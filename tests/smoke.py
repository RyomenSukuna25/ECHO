from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
import tempfile,wave,struct,math
s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
Thread(target=s.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as t:
 f=t+'/tone.wav'
 with wave.open(f,'wb') as w:
  w.setparams((1,2,16000,0,'NONE','not compressed'))
  w.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(i*2*math.pi*440/16000))) for i in range(16000)))
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
  c=b.new_context(viewport={'width':390,'height':844},permissions=['microphone'],accept_downloads=True)
  page=c.new_page();errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('dialog',lambda d:d.accept())
  page.goto(f'http://127.0.0.1:{s.server_port}/')
  page.wait_for_function('navigator.serviceWorker.controller !== null')
  page.wait_for_selector('text=No saved sessions yet.')
  assert page.locator('#transcribe').is_disabled()
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  with page.expect_file_chooser() as picker: page.locator('#browseAudio').click()
  picker.value.set_files(f)
  page.wait_for_function("!document.querySelector('#transcribe').disabled")
  assert page.locator('#sourceActions').is_visible()
  assert 'tone.wav' in page.locator('#filename').inner_text()
  page.locator('#sourceExtract').click()
  assert page.locator('#extract').is_visible() and not page.locator('#capture').is_visible()
  assert 'tone.wav' in page.locator('#extract [data-source-context]').inner_text()
  page.locator('.workspace-tabs button[data-view=transcription]').click()
  assert page.locator('#review').is_visible() and not page.locator('#extract').is_visible()
  assert 'tone.wav' in page.locator('#transcription [data-source-context]').inner_text()
  page.locator('.workspace-tabs button[data-view=all]').click()
  page.locator('#text').fill('A test transcript for storage.')
  page.locator('#save').click()
  page.wait_for_selector('text=Saved on this device.')
  assert page.locator('#words').inner_text()=='5 WORDS'
  with page.expect_download() as d: page.locator('#txt').click()
  assert open(d.value.path()).read()=='A test transcript for storage.'
  page.reload();page.locator('.entry button').first.click()
  assert page.locator('#text').input_value()=='A test transcript for storage.'
  page.locator('#record').click();page.wait_for_selector('text=Microphone active.')
  page.wait_for_timeout(1200);page.locator('#stop').click()
  page.wait_for_selector('text=Recording captured. Ready to transcribe.')
  page.wait_for_selector('text=Recording saved locally.')
  assert page.locator('#sourceActions').is_visible()
  with page.expect_download() as audio: page.locator('#downloadSource').click()
  assert len(open(audio.value.path(),'rb').read())>0
  c.set_offline(True);page.reload();page.locator('.entry button',has_text='tone').first.click()
  assert page.locator('#text').input_value()=='A test transcript for storage.'
  assert not errors,errors
  b.close()
print('UI, recording simulation, local persistence, export and offline shell smoke passed; no real ASR tested.')
