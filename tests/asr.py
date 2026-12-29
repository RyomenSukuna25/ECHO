"""Exercise actual browser Whisper inference with archival English speech."""
import re, tempfile, time, urllib.request, wave
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright

REFERENCE = "and so my fellow americans ask not what your country can do for you ask what you can do for your country"
from accuracy import wer
server=ThreadingHTTPServer(("127.0.0.1",0),SimpleHTTPRequestHandler)
Thread(target=server.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as tmp:
    fixture=Path(tmp)/"jfk.wav"
    with urllib.request.urlopen("https://raw.githubusercontent.com/ggml-org/whisper.cpp/master/samples/jfk.wav",timeout=60) as r:
        fixture.write_bytes(r.read(2000000))
    with wave.open(str(fixture)) as w:
        duration=w.getnframes()/w.getframerate()
    assert 9 < duration < 13
    with sync_playwright() as p:
        browser=p.chromium.launch()
        context=browser.new_context()
        page=context.new_page()
        page.on("dialog",lambda d:d.accept())
        page.on("pageerror",lambda e: print("Browser error:",e,flush=True))
        page.goto(f"http://127.0.0.1:{server.server_port}/")
        page.wait_for_function("navigator.serviceWorker.controller !== null")
        page.locator("#file").set_input_files(str(fixture))
        page.locator("#language").select_option("english")
        start=time.monotonic()
        page.locator("#transcribe").click()
        page.wait_for_function("() => /Transcription complete|Engine error|Engine failed|Audio error/.test(document.querySelector('#status').textContent)",timeout=180000)
        elapsed=time.monotonic()-start
        status=page.locator("#status").inner_text()
        assert status.startswith("Transcription complete"),status
        error=wer(REFERENCE,page.locator("#text").input_value())
        print(f"English WER={error:.3f}; cold elapsed={elapsed:.1f}s; audio={duration:.1f}s; cold RTF={elapsed/duration:.2f}",flush=True)
        assert error<=0.35
        assert page.locator("#segments .segment").count()>0
        page.close()
        context.set_offline(True)
        page=context.new_page()
        page.on('pageerror',lambda e: print('Offline browser error:',e,flush=True))
        page.on('requestfailed',lambda r: print('Offline request failed:',r.url,r.failure,flush=True))
        page.goto(f"http://127.0.0.1:{server.server_port}/",timeout=30000)
        page.wait_for_function('navigator.serviceWorker.controller !== null',timeout=30000)
        page.locator("#file").set_input_files(str(fixture))
        page.locator("#language").select_option("english")
        start=time.monotonic()
        page.locator("#transcribe").click()
        page.wait_for_function("() => /Transcription complete|Engine error|Engine failed|Audio error/.test(document.querySelector(\'#status\').textContent)",timeout=180000)
        assert page.locator("#status").inner_text().startswith("Transcription complete"),page.locator("#status").inner_text()
        error=wer(REFERENCE,page.locator("#text").input_value())
        print(f"Offline fresh worker WER={error:.3f}; elapsed={time.monotonic()-start:.1f}s",flush=True)
        assert error<=0.35
        assert page.locator("#segments .segment").count()>0
        browser.close()
server.shutdown()
