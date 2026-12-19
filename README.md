# ECHO — Voice Studio
Local-first PWA, no paid API or account. First-use model and runtime downloads require internet; processing is performed in the browser. This is a development preview, not a validated release.

## Run
Generate PNG icons with python scripts/icons.py, then python -m http.server 8080. Open http://localhost:8080 in Chrome. For phone use the HTTPS Pages URL after deployment. Enable Settings > Pages > Build and deployment > Source: GitHub Actions. The workflow runs checks, creates a build artifact and deploys only after smoke tests.

## Architecture
Static HTML/CSS/JavaScript for the first small release, a reusable Web Worker wrapping pinned Transformers.js 3.0.0 and multilingual Whisper Tiny/Base ONNX, WASM inference, Web Audio 16 kHz mono normalization, MediaRecorder, IndexedDB, service worker, app manifest, TXT/SRT/JSON export. React/Vite migration is deferred until core speech works. Future Manifest V3 extension must package executable dependencies rather than remote imports.

## Limitations
No real ASR accuracy, offline model inference, mobile install, long-file or mixed-language benchmarks verified yet. Initial audio decode uses whole-file RAM. Browser storage can be evicted and is not app-encrypted. No live captions, speaker diarization, system audio or summarization yet. CDN/model providers receive download requests, not audio from this app. Always obtain recording permission.
