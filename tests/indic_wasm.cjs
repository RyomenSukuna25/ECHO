// WASM-only diagnostic using the upstream Node WASM API.
const sherpa = require('sherpa-onnx');
const [model,tokens,...files] = process.argv.slice(2);
const fs = require('node:fs');
for (const file of [model,tokens,...files]) fs.accessSync(file,fs.constants.R_OK);
console.error('ECHO_STAGE recognizer initialization', JSON.stringify({model,tokens,bytes:fs.statSync(model).size}));
let recognizer;
try { recognizer = sherpa.createOfflineRecognizer({featConfig:{sampleRate:16000,featureDim:80},modelConfig:{nemoCtc:{model},tokens,numThreads:1,provider:'cpu',debug:1},decodingMethod:'greedy_search'}); } catch (error) { console.error('ECHO_INIT_FAILURE', typeof error, String(error), error?.stack || ''); throw error; }
console.error('ECHO_STAGE recognizer initialized');
try {
  for (const file of files) {
    const wave = sherpa.readWave(file);
    const stream = recognizer.createStream();
    try {
      const start = performance.now();
      stream.acceptWaveform({sampleRate:wave.sampleRate,samples:wave.samples});
      recognizer.decode(stream);
      console.log('ECHO_RESULT '+JSON.stringify({text:recognizer.getResult(stream).text,seconds:(performance.now()-start)/1000}));
    } finally { stream.free(); }
  }
} finally { recognizer.free(); }
