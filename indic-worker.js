/* Sherpa-ONNX browser engine 2.0.4, AI4Bharat IndicConformer INT8. */
const BASE='https://huggingface.co/parismitaglobalsolutions/indicconformer-sherpa-onnx/resolve/8dba92803f4f207c9f043c26583fc0447337da7f/';
const MODELS={hindi:['hi/model.int8.onnx','915c71e04dd7e5378a4057fdebb252b3a587188e4e99db6d7ce0909ad5ad05fa'],marathi:['mr/model.int8.onnx','1ea81e55c4b9b12624c9d02a5b9c1b6f7c871c78a55ff52d333f81cb5136eaf2']};
let runtime,recognizer,language,busy=false;
const send=m=>self.postMessage(m);
async function asset(path,expected,size){
 const url=BASE+path, cache=await caches.open('echo-indic-models-v1');
 let response=await cache.match(url), cached=!!response;
 send({type:'progress',status:cached?'Checking cached model':'Downloading model',file:path});
 if(!response)response=await fetch(url,{credentials:'omit'});
 if(!response.ok)throw Error('Model download HTTP '+response.status);
 const bytes=new Uint8Array(await response.arrayBuffer());
 if(bytes.length!==size)throw Error('Unexpected model size');
 const actual=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
 if(actual!==expected){if(cached)await cache.delete(url);throw Error('Model integrity check failed; retry download')}
 if(!cached){try{await cache.put(url,new Response(bytes))}catch(e){send({type:'progress',status:'Storage unavailable; model is online-only this session',file:path})}}
 return bytes;
}
async function prepare(lang){
 if(recognizer&&language===lang)return;
 if(!MODELS[lang])throw Error('Select Hindi or Marathi');
 if(recognizer)throw Error('Restart engine for another language');
 const base=new URL('./vendor/sherpa-web/assets/',self.location.href);
 send({type:'progress',status:'Loading local Indic runtime'});
 importScripts(new URL('sherpa-onnx-wasm-web.js',base).href);
 if(typeof self.SherpaOnnx!=='function')throw Error('Sherpa browser factory unavailable');
 runtime=await self.SherpaOnnx({locateFile:name=>new URL(name,base).href,print:()=>{},printErr:console.warn});
 importScripts(new URL('sherpa-onnx-asr.js',base).href);
 async function mount(name,bytes){if(runtime.FS?.writeFile)runtime.FS.writeFile('/'+name,bytes);else runtime.FS_createDataFile('/',name,bytes,true,false)}
 await mount('tokens.txt',await asset('tokens.txt','ee60967630213f31951817ac8b402b92ec18cce80718a24a49b388e56672dfb2',67605));
 await mount('model.onnx',await asset(...MODELS[lang],197595593));
 send({type:'progress',status:'Initializing IndicConformer'});
 recognizer=new OfflineRecognizer({featConfig:{sampleRate:16000,featureDim:80},modelConfig:{nemoCtc:{model:'/model.onnx'},tokens:'/tokens.txt',numThreads:1,provider:'cpu',debug:0},decodingMethod:'greedy_search'},runtime);
 language=lang;
}
self.onmessage=async({data:m})=>{
 if(busy)return;busy=true;
 try{
  await prepare(m.language);
  if(m.type==='prepare'){send({type:'ready'});return}
  if(m.type!=='transcribe')throw Error('Unknown operation');
  const samples=new Float32Array(m.pcm);
  if(!samples.length)throw Error('No audio samples');
  if(samples.length>16000*300)throw Error('Indic preview supports clips up to five minutes; split longer recordings.');
  send({type:'processing'});
  const chunks=[],step=16000*25,started=performance.now();
  console.info('ECHO Indic diagnostic', {language,pcmBytes:samples.byteLength,audioSeconds:samples.length/16000,chunkCount:Math.ceil(samples.length/step)});
  for(let offset=0;offset<samples.length;offset+=step){
   const stream=recognizer.createStream();
   try{
    const end=Math.min(samples.length,offset+step);
    stream.acceptWaveform(16000,samples.subarray(offset,end));
    recognizer.decode(stream);
    const text=recognizer.getResult(stream).text.trim();
    if(text)chunks.push({timestamp:[offset/16000,end/16000],text});
   }finally{stream.free()}
   send({type:'progress',status:'Transcribing locally',progress:Math.min(100,(offset+step)/samples.length*100)});
  }
  console.info('ECHO Indic completion', {language,audioSeconds:samples.length/16000,inferenceMs:Math.round(performance.now()-started),nonemptyChunks:chunks.length});
  send({type:'result',text:chunks.map(c=>c.text).join(' '),chunks});
 }catch(e){send({type:'error',message:e?.message||String(e)})}
 finally{busy=false}
};
