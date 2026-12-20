"""Real human speech baseline from immutable FLEURS validation shards (CC BY 4.0)."""
import hashlib, tempfile, time, urllib.request, subprocess
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from accuracy import wer
import pyarrow.parquet as pq
from playwright.sync_api import sync_playwright

SOURCES = [
    ("hindi", "hi_in", "4e6da0baee3e4dff1dbb412a20f88e80ac1a77ec", "2c6286b884069103be9a8051b12dd9dfbfe1c0c3d4834ad7ecaab1a7689518c5"),
    ("marathi", "mr_in", "4b69d7ee0e03c810139d4f6f6207f33b20596617", "b94d93579851303530cb0ae0bf66b78f60e4e2e9bc767f62c223681520f5ff0d"),
]

def fixtures(root, config, revision, digest):
    shard = root / (config + ".parquet")
    url = f"https://huggingface.co/datasets/google/fleurs/resolve/{revision}/{config}/validation-00000-of-00001.parquet"
    h = hashlib.sha256()
    with urllib.request.urlopen(url, timeout=120) as response, shard.open("wb") as out:
        while chunk := response.read(1024 * 1024):
            h.update(chunk)
            out.write(chunk)
    assert h.hexdigest() == digest, "Fixture shard checksum mismatch"
    selected = []
    for batch in pq.ParquetFile(shard).iter_batches(batch_size=8, columns=["id", "audio", "transcription"]):
        for row in batch.to_pylist():
            if not row["transcription"].strip() or not row["audio"]["bytes"]:
                continue
            if any(x[0] == row["id"] for x in selected):
                continue
            source = root / (config + ".source")
            source.write_bytes(row["audio"]["bytes"])
            wav = root / f"{config}-{row['id']}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-ac", "1", "-ar", "16000", str(wav)], check=True)
            import wave
            with wave.open(str(wav)) as f:
                duration = f.getnframes() / f.getframerate()
            if 3 <= duration <= 25:
                selected.append((row["id"], wav, row["transcription"], duration))
            if len(selected) == 3:
                return selected
    raise AssertionError("Insufficient distinct speech fixtures")

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), SimpleHTTPRequestHandler)
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context()
            page = context.new_page()
            page.on("dialog", lambda d: d.accept())
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.wait_for_function("navigator.serviceWorker.controller !== null")
            for language, config, revision, digest in SOURCES:
                scores = []
                for ident, wav, reference, duration in fixtures(Path(tmp), config, revision, digest):
                    page.locator("#file").set_input_files(str(wav))
                    page.locator("#language").select_option(language)
                    start = time.monotonic()
                    page.locator("#transcribe").click()
                    page.wait_for_function("() => /Transcription complete|Engine error|Engine failed|Audio error/.test(document.querySelector('#status').textContent)", timeout=180000)
                    elapsed = time.monotonic() - start
                    status = page.locator("#status").inner_text()
                    assert status.startswith("Transcription complete"), status
                    hypothesis = page.locator("#text").input_value()
                    assert hypothesis.strip(), "Empty transcription"
                    assert page.locator("#segments .segment").count() > 0
                    score = wer(reference, hypothesis)
                    scores.append(score)
                    print(f"{language} FLEURS id={ident} WER={score:.3f} seconds={elapsed:.2f} audio={duration:.2f} RTF={elapsed/duration:.2f}", flush=True)
                print(f"{language} mean utterance WER={sum(scores)/len(scores):.3f} (n={len(scores)})", flush=True)
            browser.close()
    finally:
        server.shutdown()

if __name__ == "__main__":
    main()
