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
    // Parse the fixture directly: the WASM readWave wrapper returned no samples.
    // Python fixtures are PCM16 mono WAV; reject unexpected encodings.
    const buf = fs.readFileSync(file);
    if (buf.toString('ascii',0,4)!=='RIFF'||buf.toString('ascii',8,12)!=='WAVE') throw Error('Invalid WAV: '+file);
    let fmt, data;
    for(let p=12;p+8<=buf.length;){
      const n=buf.readUInt32LE(p+4), end=p+8+n;
      if(end>buf.length) throw Error('Truncated WAV chunk');
      const tag=buf.toString('ascii',p,p+4);
      if(tag==='fmt ') fmt=buf.subarray(p+8,end);
      if(tag==='data') data=buf.subarray(p+8,end);
      p=end+(n%2);
    }
    if(!fmt||fmt.length<16||fmt.readUInt16LE(0)!==1||fmt.readUInt16LE(2)!==1||fmt.readUInt16LE(14)!==16||!data?.length||data.length%2) throw Error('Expected mono PCM16 WAV: '+file);
    const sampleRate=fmt.readUInt32LE(4);
    if(sampleRate!==16000) throw Error('Expected 16 kHz fixture');
    const samples=new Float32Array(data.length/2);
    for(let i=0;i<samples.length;i++) samples[i]=data.readInt16LE(i*2)/32768;
    const wave={sampleRate,samples};
    console.error('ECHO_STAGE waveform ready',JSON.stringify({file,sampleRate,samples:samples.length}));
    const stream = recognizer.createStream();
    try {
      const start = performance.now();
      // WASM wrapper differs from the native Node addon: positional arguments.
      console.error('ECHO_STAGE acceptWaveform signature', stream.acceptWaveform.toString().slice(0,600));
      if (stream.acceptWaveform.length !== 2) throw Error('Unexpected WASM acceptWaveform arity: '+stream.acceptWaveform.length);
      stream.acceptWaveform(wave.sampleRate,wave.samples);
      console.error('ECHO_STAGE waveform accepted');
      recognizer.decode(stream);
      console.log('ECHO_RESULT '+JSON.stringify({text:recognizer.getResult(stream).text,seconds:(performance.now()-start)/1000}));
    } finally { stream.free(); }
  }
} finally { recognizer.free(); }
