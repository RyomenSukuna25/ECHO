"""Independent local CPU candidate benchmark; not browser release evidence."""
import tempfile, time, urllib.request, wave
from pathlib import Path
import numpy as np
import sherpa_onnx
from multilingual import SOURCES, fixtures, MAX_MEAN_WER, MAX_CLIP_WER
from accuracy import wer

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
    passed = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        tokens = root / "tokens.txt"
        download("tokens.txt", tokens)
        for language, config, revision, digest in SOURCES:
            model = root / (language + ".onnx")
            download(config.split("_")[0] + "/model.int8.onnx", model)
            recognizer = sherpa_onnx.OfflineRecognizer.from_nemo_ctc(
                model=str(model), tokens=str(tokens), num_threads=2,
                decoding_method="greedy_search")
            scores = []
            for ident, wav, reference, duration in fixtures(root, config, revision, digest):
                with wave.open(str(wav)) as f:
                    assert f.getsampwidth() == 2 and f.getframerate() == 16000 and f.getnchannels() == 1
                    pcm = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(np.float32)/32768
                start = time.monotonic()
                stream = recognizer.create_stream()
                stream.accept_waveform(16000, pcm)
                recognizer.decode_stream(stream)
                hypothesis = stream.result.text
                elapsed = time.monotonic()-start
                score = wer(reference, hypothesis)
                scores.append(score)
                print(f"{language} {ident} WER={score:.3f} RTF={elapsed/duration:.3f} reference={reference!r} hypothesis={hypothesis!r}", flush=True)
            mean = sum(scores)/len(scores)
            print(f"{language} mean WER={mean:.3f} max={max(scores):.3f}", flush=True)
            passed.append(mean <= MAX_MEAN_WER and max(scores) <= MAX_CLIP_WER)
            del stream, recognizer
            model.unlink()
    assert all(passed), "Indic candidate fails existing smoke thresholds"

if __name__ == "__main__":
    main()
