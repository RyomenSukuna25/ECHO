"""WASM runtime diagnostic in Node; not browser release evidence."""
import tempfile, time, urllib.request, wave
from pathlib import Path
import json, subprocess
from multilingual import SOURCES, fixtures, MAX_MEAN_WER, MAX_CLIP_WER
from accuracy import wer
from indic_browser import browser_trial

BASE = "https://huggingface.co/parismitaglobalsolutions/indicconformer-sherpa-onnx/resolve/8dba92803f4f207c9f043c26583fc0447337da7f/"
def download(name, dest):
    import hashlib
    h = hashlib.sha256()
    with urllib.request.urlopen(BASE + name, timeout=180) as r, dest.open("wb") as f:
        while chunk := r.read(1024*1024):
            h.update(chunk)
            f.write(chunk)
    print(name, dest.stat().st_size, h.hexdigest(), flush=True)

def main():
    subprocess.run(['node', 'tests/indic_browser_inventory.cjs'], check=True, timeout=60)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        tokens = root / "tokens.txt"
        download("tokens.txt", tokens)
        passed = []
        for language, config, revision, digest in SOURCES:
            model = root / (language + ".onnx")
            download(config.split("_")[0] + "/model.int8.onnx", model)
            clips = list(fixtures(root, config, revision, digest))
            proc = subprocess.run(["node", "tests/indic_wasm.cjs", str(model), str(tokens), *[str(c[1]) for c in clips]], capture_output=True, text=True, timeout=600)
            print(proc.stdout, flush=True)
            for line in proc.stderr.splitlines():
                print(line if len(line) < 2000 else line[:200] + " [generated runtime line omitted]", flush=True)
            proc.check_returncode()
            results = [json.loads(line.removeprefix("ECHO_RESULT ")) for line in proc.stdout.splitlines() if line.startswith("ECHO_RESULT ")]
            assert len(results) == len(clips) and clips, "Missing WASM results"
            scores = []
            for (ident, wav, reference, duration), result in zip(clips, results):
                score = wer(reference, result["text"])
                scores.append(score)
                print(f"{language} {ident} WER={score:.3f} RTF={result['seconds']/duration:.3f} reference={reference!r} hypothesis={result['text']!r}", flush=True)
            mean = sum(scores)/len(scores)
            print(f"{language} WASM mean WER={mean:.3f} max={max(scores):.3f}", flush=True)
            passed.append(mean <= MAX_MEAN_WER and max(scores) <= MAX_CLIP_WER)
            browser_trial(root, model, tokens, clips, language)
            model.unlink()
        assert len(passed) == len(SOURCES) and all(passed), "WASM candidate fails existing smoke thresholds"

if __name__ == "__main__":
    main()
