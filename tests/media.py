"""Exercise local extraction from a real encoded MP4 with a synthetic audio track."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile,subprocess,wave
server=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
Thread(target=server.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/'clip.mp4'
    subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=c=blue:s=160x120:r=15','-f','lavfi','-i','sine=frequency=440:sample_rate=44100','-t','2','-metadata','title=ECHO Test Track','-metadata','artist=ECHO Test Artist','-c:v','mpeg4','-c:a','aac',str(src)],check=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        context=browser.new_context(accept_downloads=True,viewport={'width':390,'height':844})
        page=context.new_page()
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        page.wait_for_function('navigator.serviceWorker.controller !== null')
        with page.expect_file_chooser() as chooser: page.locator('#extractBrowse').click()
        chooser.value.set_files(str(src))
        page.wait_for_function("!document.querySelector('#extractAudio').disabled")
        page.locator('#inspectTrack').click()
        page.wait_for_function("document.querySelector('#trackInfo').textContent.includes('ECHO Test Track')",timeout=120000)
        assert 'ECHO Test Artist' in page.locator('#trackInfo').inner_text()
        for fmt,offline in (('mp3',False),('wav',False),('mp3',True),('wav',True)):
            if offline:
                page.close()
                context.set_offline(True)
                page=context.new_page()
                page.goto(f'http://127.0.0.1:{server.server_port}/')
                page.wait_for_function('navigator.serviceWorker.controller !== null')
                page.locator('#file').set_input_files(str(src))
            page.locator('#audioFormat').select_option(fmt)
            page.locator('#extractAudio').click()
            page.wait_for_function("() => /Audio ready|Extraction failed/.test(document.querySelector('#mediaStatus').textContent)",timeout=240000)
            assert page.locator('#mediaStatus').inner_text().startswith('Audio ready'),page.locator('#mediaStatus').inner_text()
            with page.expect_download() as d: page.locator('#downloadAudio').click()
            output=Path(tmp)/(('offline-' if offline else 'online-')+fmt)
            d.value.save_as(str(output))
            assert output.stat().st_size>1000
            result=subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=codec_name','-of','default=nw=1:nk=1',str(output)],text=True).strip()
            assert result==('mp3' if fmt=='mp3' else 'pcm_s16le'),result
            if fmt=='wav':
                with wave.open(str(output)) as w:
                    assert 1.9<w.getnframes()/w.getframerate()<2.2
            print(f'{fmt} offline={offline}: codec and output verified',flush=True)
        browser.close()
server.shutdown()
print('Real MP4 soundtrack extraction passed for MP3 and WAV, online and offline fresh pages')
