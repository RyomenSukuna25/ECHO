"""Chromium worker diagnostic using the exact existing Indic speech fixtures."""
import base64, functools, http.server, shutil, threading, wave
from pathlib import Path
from playwright.sync_api import sync_playwright
from accuracy import wer
from multilingual import MAX_MEAN_WER, MAX_CLIP_WER

def browser_trial(root, model, tokens, clips, language):
    root = Path(root)
    site = root / "browser"
    site.mkdir(exist_ok=True)
    runtime = Path("vendor/sherpa-web/assets").resolve()
    assert (runtime / "sherpa-onnx-wasm-web.js").is_file(), "Missing browser runtime"
    assert (runtime / "sherpa-onnx-wasm-web.wasm").is_file(), "Missing browser WASM"
    (site / "runtime").symlink_to(runtime, target_is_directory=True)
    (site / "model.onnx").symlink_to(model.resolve())
    (site / "tokens.txt").symlink_to(tokens.resolve())
    shutil.copyfile("tests/indic-browser-worker.js", site / "worker.js")
    (site / "index.html").write_text("<!doctype html><title>Indic browser benchmark</title>")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            try:
                page = browser.new_page()
                page.on("console", lambda msg: print("BROWSER", msg.text[:500], flush=True))
                page.on("pageerror", lambda err: print("BROWSER ERROR", err, flush=True))
                page.on("requestfailed", lambda req: print("BROWSER REQUEST FAILED", req.url, req.failure, flush=True))
                glue = (runtime / "sherpa-onnx-wasm-web.js").read_text()
                print("BROWSER GLUE HEAD", glue[:1800], flush=True)
                print("BROWSER GLUE TAIL", glue[-1800:], flush=True)
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                page.evaluate("""async () => {
                    window.echoWorker = new Worker('/worker.js');
                    let seq=0;
                    window.echoRequest = (payload, transfer=[]) => new Promise((resolve,reject)=>{
                        const id=++seq;
                        const cleanup=()=>{clearTimeout(timer);echoWorker.removeEventListener('message',reply);echoWorker.removeEventListener('error',fail);};
                        const fail=e=>{cleanup();reject(Error(e.message||'Worker failure'));};
                        const reply=e=>{if(e.data.id!==id)return;cleanup();if(e.data.error)reject(Error(e.data.error+' '+(e.data.stack||'')));else resolve(e.data);};
                        const timer=setTimeout(()=>{cleanup();echoWorker.terminate();reject(Error('Worker timeout'));},180000);
                        echoWorker.addEventListener('message',reply);
                        echoWorker.addEventListener('error',fail);
                        echoWorker.postMessage({...payload,id},transfer);
                    });
                    await echoRequest({type:'load',runtimeUrl:'/runtime/',modelUrl:'/model.onnx',tokensUrl:'/tokens.txt'});
                }""")
                scores=[]
                for ident, wav, reference, duration in clips:
                    with wave.open(str(wav), "rb") as f:
                        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(1,2,16000)
                        pcm=base64.b64encode(f.readframes(f.getnframes())).decode("ascii")
                    result=page.evaluate("""async b64=>{
                        const bytes=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));
                        const view=new DataView(bytes.buffer);
                        const samples=new Float32Array(bytes.length/2);
                        for(let i=0;i<samples.length;i++)samples[i]=view.getInt16(i*2,true)/32768;
                        return echoRequest({type:'decode',sampleRate:16000,samples},[samples.buffer]);
                    }""", pcm)
                    score=wer(reference,result["text"])
                    scores.append(score)
                    print(f"{language} {ident} BROWSER WER={score:.3f} RTF={result['seconds']/duration:.3f} reference={reference!r} hypothesis={result['text']!r}",flush=True)
                assert scores and sum(scores)/len(scores)<=MAX_MEAN_WER and max(scores)<=MAX_CLIP_WER, "Browser Indic accuracy gate failed"
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        shutil.rmtree(site)
