"""Release gate: exercise shipped UI + worker, same real speech, then fresh offline worker."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
import tempfile, time
from playwright.sync_api import sync_playwright
from multilingual import SOURCES, fixtures, MAX_MEAN_WER, MAX_CLIP_WER
from accuracy import wer

def main():
    server=ThreadingHTTPServer(("127.0.0.1",0),SimpleHTTPRequestHandler)
    Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/"
    try:
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
            browser=p.chromium.launch()
            for language, config, revision, digest in SOURCES:
                clips=fixtures(Path(tmp),config,revision,digest)
                context=browser.new_context(viewport={"width":390,"height":844},accept_downloads=True)
                page=context.new_page()
                page.on("dialog",lambda d:d.accept())
                page.goto(url)
                page.wait_for_function("navigator.serviceWorker.controller !== null")
                scores=[]
                def transcribe(page,clip):
                    ident,wav,reference,duration=clip
                    page.locator("#file").set_input_files(str(wav))
                    page.wait_for_function("!document.querySelector('#transcribe').disabled")
                    page.locator("#language").select_option(language)
                    start=time.monotonic()
                    page.locator("#transcribe").click()
                    page.wait_for_function("() => /Transcription complete|Engine error|Engine failed|Audio error/.test(document.querySelector('#status').textContent)",timeout=360000)
                    elapsed=time.monotonic()-start
                    assert page.locator("#status").inner_text().startswith("Transcription complete"),page.locator("#status").inner_text()
                    score=wer(reference,page.locator("#text").input_value())
                    print(f"{language} shipped UI {ident} WER={score:.3f} RTF={elapsed/duration:.3f}",flush=True)
                    assert page.locator("#segments .segment").count()>0
                    with page.expect_download() as download: page.locator("#srt").click()
                    assert "-->" in Path(download.value.path()).read_text()
                    return score
                for clip in clips: scores.append(transcribe(page,clip))
                assert sum(scores)/len(scores)<=MAX_MEAN_WER and max(scores)<=MAX_CLIP_WER,scores
                page.close()
                context.set_offline(True)
                page=context.new_page()
                page.goto(url)
                assert transcribe(page,clips[0])<=MAX_CLIP_WER
                context.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
if __name__=="__main__":main()
