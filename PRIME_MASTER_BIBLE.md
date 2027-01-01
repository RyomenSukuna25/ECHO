# ECHO — Prime Master Bible
## Locked decisions
Name ECHO. First deliver a working PWA, then a Chrome extension. Develop through GitHub. Avoid paid APIs and subscriptions.
## 0.1.0 — GitHub bootstrap
Port of the local prototype into a concise static implementation: recording/import, local model worker, editable transcripts, timestamps, local session storage, TXT/SRT/JSON, icon and PWA manifest. GitHub Actions smoke and Pages deployment workflow. UI palette charcoal/lime remains provisional. React/Vite deferred to reduce first-release dependencies.
## Release gates
- CI UI/storage/recording simulation pass.
- Actual English/Hindi/Marathi audio transcription; record speed and errors.
- HTTPS installation and updates retaining data, fully cached model inference offline.
- Long recordings, memory, interruption, error recovery.
- Only after core reliability: live captions, speaker differentiation, intelligence and extension.
No real audio inference or device installation yet verified. Update this file with each development commit.

## 2026-12-20 — CI runner compatibility
Run 50554109219 passed icon generation and JS syntax checks but Playwright rejected Ubuntu 26.04. Pin both jobs to Ubuntu 24.04; retain all smoke and deployment gates. New CI verification pending.

## 2026-12-20 — Real speech release gate
Build 50555683700 passed UI smoke and artifact generation; Pages deployment failed. Add actual English Whisper browser inference against public JFK archival audio from whisper.cpp, measuring WER and cold elapsed time with timestamp assertion. One clip only; multilingual, offline and device gates remain pending. Fixture upstream master is not yet pinned. CI results pending.

## 2026-12-20 — Offline inference regression
Run 50572077389 passed online English ASR and UI verification; deploy failed. Extend the real speech gate to close the original page, disable network, reopen the cached app and transcribe with a fresh worker. Offline result pending; do not claim offline readiness until CI passes. No runtime dependency changes.

## 2026-12-20 — Unicode accuracy gate
Build 50587600770 verification passed, deployment failed. Replace Latin-only scoring with NFC-normalized Unicode letter/mark/number tokenization and reject empty references. Eight local Python cases passed (English, Hindi, Marathi, code-switching, combining marks, empty hypothesis/reference). CI will run the same assertions before speech inference. This fixes scoring, not multilingual ASR itself. Fixture pinning, real multilingual recordings, Pages activation and physical-device tests still pending. No runtime changes.

## 2026-12-20 — Audio Studio redesign and video soundtrack extraction
Owner rejected the initial UI and requested soundtrack extraction from downloaded reels/videos. Replace long-form dark interface with a compact light studio, responsive tool cards and mobile bottom navigation while retaining existing IDs, icon, IndexedDB schema and ASR behavior. Add same-origin FFmpeg WASM single-thread engine, pinned @ffmpeg/ffmpeg 0.12.15 and @ffmpeg/core 0.12.10, fetched at CI build and lazily loaded locally. Extract first audio stream as MP3 or PCM WAV; preview and download, cancel, no upload. 150 MB preview safety cap; no music/vocal isolation. Cache engine resources after use, bump shell cache, retain user data. Add real MP4 conversion gate (synthetic tone track, not speech fixture), check output codecs/duration. All new behavior pending CI; previous build 50639090220 passed UI, scoring and English online/offline gates. Owner reported Pages enabled; deployment retry requested. Multilingual accuracy and physical mobile testing still pending.

## 2026-12-20 — Media CI prerequisite
Run 50639809399 passed dependency installation, syntax, eight Unicode scoring cases and UI/storage/offline shell smoke. Media test failed before browser extraction because Ubuntu runner lacked native ffmpeg. Install ffmpeg and ffprobe explicitly for fixture generation and independent output verification; keep actual conversion gate unchanged. Previous deployment retry 50639090220 succeeded. New media/ASR gates pending. No app runtime changes or physical device claims.

## 2026-12-20 — Offline soundtrack release gate
Run 50640018008 passed verification and Pages deployment, including actual MP4 to MP3/WAV conversion and English online/offline inference. Extend media test to close the page, disable networking and reopen the cached app before each offline conversion; independently verify codecs and WAV duration. No runtime changes. New CI pending; direct public HTTPS probe unavailable, physical device and multilingual speech gates still open.

## 2026-12-21 — Real multilingual baseline integration
Build 50652981426 passed verification and deployment. Add independent CI baseline job using three distinct Hindi and three Marathi human speech utterances from immutable FLEURS validation shards (Google FLEURS, CC BY 4.0, https://huggingface.co/datasets/google/fleurs). Verify shard SHA-256, decode genuine audio to PCM, exercise actual browser Whisper, require nonempty timestamped results and report per-utterance WER and real-time factor. No arbitrary accuracy threshold until measured; this diagnostic job does not block deployment of existing English/audio functionality. No runtime or user data changes. Hinglish fixture, multilingual quality thresholds, mobile and recovery remain open. New CI pending; direct public HTTPS probe unsuccessful.

## 2026-12-21 — Multilingual release gate and controlled model comparison
Build 50697273837 completed, but prior baseline reported unacceptable Hindi/Marathi WER. Benchmark both existing Tiny and Base q8 models on the identical six checksum-verified FLEURS clips, in separate browser contexts, logging reference/hypothesis, WER and end-to-end speed. Provisional smoke criteria: mean WER <= 0.50 per language and worst clip <= 1.0. Require the current default Tiny to qualify before deploying; if only Base qualifies, separately evaluate and change default with regression tests. Gate future Pages deploy on the multilingual job; existing deployed build remains available. No model/runtime/user-data changes. CI pending; not production accuracy certification. Hinglish, physical device, recording recovery remain open.

## 2026-12-21 — Isolate multilingual quantization failure
Run 50816213736: verify passed, deployment skipped, both q8 models failed real speech gate. Tiny Hindi/Marathi mean WER 5.067/3.849; Base 1.000/3.276. Logs show wrong scripts and repetition. Test fp32 weights for explicitly selected Hindi and Marathi, leave English and other languages on previously verified q8. Include precision in worker model cache identity and language in prepare request; bump shell cache without deleting runtime/model or user data. Same six real clips and unchanged WER gate will determine whether precision is responsible. Increased first-use downloads and memory expected; not yet measured. No claim that fp32 fixes accuracy; CI pending, physical device and Hinglish still open. If fp32 fails, inspect forced language tokens and evaluate a newer pinned runtime and/or Indic-specific ONNX model.

## 2026-12-21 — Multilingual runtime trial
Run 50817131689 failed: fp32 Tiny Hindi/Marathi WER 1.022/1.248, Base Hindi first clip 1.0 then empty-token decoder error. English/media verification passed, deployment skipped. Revert multilingual precision to q8 and test pinned Transformers.js 3.7.2 only for explicit Hindi/Marathi; use ISO language codes and log generation config language/task mappings in benchmark. English remains on 3.0.0. This changes runtime and language representation together, not a single-variable experiment; compare against prior q8 baseline. Keep thresholds and deployment gate intact. New CI pending; mobile memory and offline multilingual unverified.

## 2026-12-21 — Independent IndicConformer candidate benchmark
Run 50826277322 failed multilingual gate; English/media passed. New runtime trial reproduced prior q8 WER (Hindi/Marathi Tiny 5.067/3.849, Base 1.000/3.276). Add independent Sherpa-ONNX CPU diagnostic on identical six FLEURS fixtures, using community AI4Bharat CTC INT8 exports pinned to HF revision 8dba92803f4f207c9f043c26583fc0447337da7f (https://huggingface.co/parismitaglobalsolutions/indicconformer-sherpa-onnx). Log model hashes, WER, reference/hypothesis and RTF; same thresholds. Native diagnostic only, not proof of browser compatibility; no production code or deployment gate changes. Model provenance/license and browser WASM integration must be validated before shipping. CI pending.

## 2026-12-21 — Repair Indic benchmark dependency
Run 50837950415 verify passed, multilingual baseline failed, deploy skipped. Indic candidate job 156902147762 stopped before inference: pip found no matching sherpa-onnx 1.12.14 distribution on Python 3.12. Pin 1.12.26, explicitly listed by the runner and published on PyPI. Keep fixtures, accuracy gates and production code unchanged. Candidate accuracy and browser feasibility remain unverified; next CI must execute real inference.

## 2026-12-22 — WASM compatibility diagnostic
Build 50850620078: native Indic candidate passed; browser Whisper gate failed; verify passed and deployment skipped. Add independent Node WebAssembly benchmark using pinned sherpa-onnx 1.12.26 and its upstream NeMo CTC example API (nodejs-examples/test-offline-nemo-ctc.js at v1.12.26). Reuse identical pinned models, fixtures and thresholds; log WER and RTF, release stream/recognizer resources. This isolates WASM kernel/model compatibility before browser integration; Node success is not browser, mobile or offline proof. No production changes or gate relaxation. CI pending.

## 2026-12-22 — WASM initialization diagnostics
Build 50885453190: native candidate and verify passed; WASM failed before any result with numeric C++ exception 413115952, Whisper gate failed and deployment skipped. Explicitly configure 16 kHz/80-bin features and greedy decoding, enable recognizer debug, check readable files and log initialization stages. Use object waveform argument; suppress only oversized generated JS lines in diagnostic output. No threshold or production changes. This is a diagnostic trial, not a proven fix; CI must establish compatibility.

## 2026-12-22 — Controlled WASM runtime upgrade
Build 50895386811: verify and native Indic passed, WASM initialization still throws 413115952 despite readable model and correct NeMo configuration. Whisper gate failed; deploy skipped. Test published sherpa-onnx WASM 2.0.4 (https://www.npmjs.com/package/sherpa-onnx) instead of 1.12.26 in diagnostic job only. Keep model revision, fixtures, decoding config and thresholds unchanged; log exception and runtime version. Node WASM success would not prove browser compatibility. No production or user-data changes. CI pending.

## 2026-12-22 — WASM initialization passed; repair fixture input
Build 17 (50906740020) on bba94c96: Sherpa 2.0.4 initializes Hindi IndicConformer successfully, reads model metadata; fails at OfflineStream.acceptWaveform because samples is undefined after readWave. Replace wrapper WAV loading in Node benchmark with strict RIFF PCM16 mono 16 kHz parser and Float32 normalization; log sample count. Keep model, runtime, fixtures and accuracy thresholds unchanged. Upstream WASM example confirms object {sampleRate,samples}. Native Indic and verify passed; Whisper baseline failed; deployment skipped. New test pending; browser integration still not verified.


## 2026-12-22 — WASM waveform API correction
Build 18 (50918613635): recognizer initialized and strict PCM parser produced 195840 samples, but sherpa-onnx-asr.js:1899 dereferenced undefined samples. Native addon object signature is not the WASM positional signature. Trial sampleRate,samples positional call with arity guard and function signature logging; unchanged fixtures, model, runtime and WER gates. Verify and native candidate passed; deployment skipped. Pending CI; no production change.

## 2026-12-22 — Browser distribution inventory
Build 19 (50929789211): Node WASM Hindi/Marathi mean WER 0.187/0.184, all six clips pass existing thresholds; production Whisper gate still fails and deploy skipped. Each INT8 model is 197595593 bytes. Add a diagnostic inventory of the exact installed npm package entry, browser/export metadata, JS/WASM/data assets and runtime environment markers before choosing a browser loader. Run in existing WASM job before inference. This is packaging evidence, not browser inference or a production integration; no threshold, production, or user data changes.

## 2026-12-25 — Browser loader boundary diagnostic
Run 50958235797 confirms the npm entry is Node CommonJS and the WASM glue has web/worker markers. Add bounded source excerpts for loader exports, environment detection, virtual filesystem and initialization hooks to identify a safe browser adapter. Existing Node speech benchmark and production gate remain unchanged. Browser inference is not yet proven; CI pending.

## 2026-12-28 — Independent browser engine integration trial
Run 51681624353 verified Node WASM Hindi/Marathi mean WER 0.187/0.184; Whisper browser baseline failed. Add isolated classic browser worker using pinned Sherpa 2.0.4, awaited runtime initialization, same-origin virtual filesystem asset mounting, PCM decoding and cleanup. Extend existing Indic WASM CI job with Chromium and the same six real FLEURS clips and unchanged WER thresholds. Browser export compatibility, accuracy and memory not yet verified; production routing, deployment gate and user data unchanged. Model licensing, offline/mobile/Hinglish remain open.

## 2026-12-29 — Browser-specific runtime trial
Build 22 (52290351725) failed Chromium initialization with require is not defined; Hindi Node WASM WER 0.187, verify and native candidate passed, deploy skipped. Replace Node loader in browser diagnostic with upstream sherpa_onnx_web 2.0.4 package assets from pub.dev, log archive SHA256 and require expected files; support classic Module initialization and factory form, preserve real fixtures and thresholds. Package availability, API compatibility and inference pending CI; no production routing, deployment gate or data changes.

## 2026-12-29 — Browser startup boundary diagnostic
Build 23 (52373386061) fetched only browser JS, no WASM request before 180s timeout. Add factory export discovery, callback/abort/locateFile logging, 45s classic callback failure, glue head/tail and network failure diagnostics; unchanged speech fixtures and WER gates. Experimental only; no production routing change.


### 2026-12-29 — Build 24 factory correction
Build 52393067870 failed browser initialization: downloaded glue explicitly declares `var SherpaOnnx` as async factory; worker incorrectly waited for classic callback. Add exact exported factory to detection and log its type. Existing real speech gates unchanged; Node Hindi mean WER 0.187, verify and native candidate passed, Whisper baseline failed. Browser inference and deployment remain unverified pending CI.

## 2026-12-29 — Product integration and owner-reported mobile import defects
Build 25 (52402037729) passed isolated Chromium IndicConformer on all six real FLEURS clips, Hindi/Marathi mean WER .187/.184; old Whisper gate failed. Owner video shows Android audio/video chooser opening Recorder playback rather than returning a file; no new file appears. Replace mixed media accept filter/invisible overlay with explicit generic Files picker actions for audio and reels, source status, next actions, save/download original and automatic recording persistence. Preserve current source before replacement by saving it locally; do not upload user media. Route Hindi/Marathi to production classic Sherpa browser worker using proven 2.0.4 factory and pinned hashed 198 MB models, lazy model download/cache, interval timestamps (25 s chunks, not word timing), five-minute Indic preview cap. Keep English Whisper path, app icon and IndexedDB schema. Pin browser package archive checksum from build 25; include runtime and provenance in deploy artifact. Replace obsolete Whisper release blocker with shipped UI real Hindi/Marathi WER+SRT+fresh offline gate, while retaining independent Indic WASM gate and English/media/UI gates; legacy Whisper multilingual comparison remains manual diagnostic only. Extend simulated mobile chooser/recording and reel extraction tests. All new app changes pending CI; not physical Android verification, not full redesign, not Hinglish or vocal isolation. Potential memory/storage/CORS issues remain release blockers.

## 2026-12-30 — ECHO 0.4 focused workspace candidate
Build 26 passed shipped UI, English, Hindi/Marathi and offline media/ASR, Pages deployment. Add responsive visual hero and functional Overview, Record, Audio lab, Transcript and Library views, shared source context, route source actions and mobile navigation without replacing engines or database. Overview remains default for continuity; focused views are optional. Extend mobile smoke test to verify navigation and source retention. Bump shell cache only. Pending CI and physical Android review; no claim of music separation, Hinglish or full premium redesign.

## 2026-12-30 — Audio Lab increment
Build 27 UI and MP4 extraction passed; English online WER 0, offline test timed out and deploy skipped. Bound offline navigation and add failure diagnostics; retain offline accuracy gate. Add local embedded title/artist/album metadata reader using existing FFmpeg runtime, optional soundtrack start/end trimming, and metadata fixture test. This is not acoustic fingerprint recognition or source separation; no external catalogue or paid API selected. Pending CI; offline English root cause not yet established.

## 2026-12-30 — Indic long-audio diagnostic
Build 28 (52600631590) passed verify, Indic WASM, candidate and deploy. Add local worker diagnostics for PCM allocation, chunk count and elapsed inference time without logging speech or changing the five-minute safety cap. Existing speech gates unchanged. CI pending; bounded decoding, recovery and mobile memory remain open.

## 2026-12-30 — Optional Supabase backup candidate
Owner supplied ECHO public URL/publishable key and confirmed SQL/RLS and email setup. Add direct Auth REST signup/login/logout, in-memory token only, explicit transcript-only backup and private list; no audio upload, no automatic sync, no persisted password or token, no service key. Keep local app independent. Include module in shell and deployment. Live authenticated RLS and cross-account tests pending; no claim of verified cloud connection. Session expiry requires sign-in again. Cloud restore and audio storage deferred.

## 2026-12-31 — Cloud restoration increment
Build 30 (52691360893) completed successfully. Add explicit restore as new local transcript-only copy, never overwrite local sessions, and in-memory refresh token renewal before authenticated requests. No audio upload or automatic sync. Clear cloud list when auth is lost. Live two-account RLS, email confirmation and restoration verification remain pending; new commit CI pending. Repeated restore intentionally creates separate copies.

## 2026-12-31 — Cloud contract and anonymous security gate
Build 31 queued at inspection; this commit supersedes it on main. Restrict list by authenticated ID, reject foreign rows before rendering, report uncertain server logout and avoid global logout. Add browser contract with intercepted API covering sign-in, refresh, backup without audio, local restoration, logout and two-account fixture rejection. This does not prove Supabase RLS. Add separate manually dispatched live read-only anonymous SELECT privilege test (limit=0; require PostgreSQL 42501). No production accounts or credentials created, no private records retrieved, no audio storage enabled. Owner must verify email confirmation redirect and authenticated cross-account RLS before enabling private audio backups. CI pending.


## 2026-12-31 — Preserve previous session before microphone capture
Build 32 (52847102113) passed all shipped speech and extraction gates; multilingual baseline skipped. Save the existing local session before requesting microphone access, so starting a new recording cannot discard unsaved prior audio or text. If persistence fails, do not start capture. This is a narrow data-loss correction, not interrupted-recording recovery. CI pending.

## 2027-01-01 — Bound transcription resampling allocation
Build 33 (52897162709) passed verify, Indic candidate, Indic WASM and deploy; multilingual baseline skipped. Enforce the existing five-minute worker limit before allocating the resampling context in the UI. This does not bound initial decode memory or implement recording recovery. CI pending; verify rejection of longer audio and existing short audio behavior.


## 2027-01-01 — Local recording checkpoints
Build 34 (53027771293) passed verify, Indic candidate, Indic WASM and deploy; multilingual baseline skipped. Persist cumulative recording snapshots under a unique session ID on each nonempty MediaRecorder chunk; finalize using the same ID after queued writes. Existing sessions and database schema are retained. This is an initial recovery implementation; cumulative snapshots can increase storage/write pressure and incomplete containers may not decode. Browser interruption, long-recording memory and offline validation remain required. CI pending.
