// WASM-only diagnostic using the upstream v1.12.26 Node API.
const sherpa = require('sherpa-onnx');
const [model,tokens,...files] = process.argv.slice(2);
const recognizer = sherpa.createOfflineRecognizer({modelConfig:{nemoCtc:{model},tokens,numThreads:1,provider:'cpu'}});
try {
  for (const file of files) {
    const wave = sherpa.readWave(file);
    const stream = recognizer.createStream();
    try {
      const start = performance.now();
      stream.acceptWaveform(wave.sampleRate,wave.samples);
      recognizer.decode(stream);
      console.log('ECHO_RESULT '+JSON.stringify({text:recognizer.getResult(stream).text,seconds:(performance.now()-start)/1000}));
    } finally { stream.free(); }
  }
} finally { recognizer.free(); }
