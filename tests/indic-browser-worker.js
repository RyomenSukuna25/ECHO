/* Experimental local Sherpa-ONNX 2.0.4 worker; not production-routed. */
let runtime, recognizer, busy=false;
async function load({runtimeUrl,modelUrl,tokensUrl}) {
  if(runtime) throw Error('Use a new worker for each model');
  const base=new URL(runtimeUrl,self.location.href);
  if(base.origin!==self.location.origin) throw Error('Runtime must be same-origin');
  let ready;
  const initialized=new Promise(resolve=>{ready=resolve;});
  self.Module={locateFile:name=>new URL(name,base).href,onRuntimeInitialized:()=>ready(self.Module)};
  // The browser distribution may expose a factory or a classic Module object.
  importScripts(new URL('sherpa-onnx-wasm-web.js',base).href);
  runtime=typeof Module==='function'?await Module({locateFile:name=>new URL(name,base).href}):await initialized;
  importScripts(new URL('sherpa-onnx-asr.js',base).href);
  if(typeof OfflineRecognizer!=='function') throw Error('OfflineRecognizer unavailable');
  async function mount(name,url){
    const resolved=new URL(url,self.location.href);
    if(resolved.origin!==self.location.origin) throw Error('Test assets must be same-origin');
    const response=await fetch(resolved);
    if(!response.ok) throw Error('Asset HTTP '+response.status);
    const bytes=new Uint8Array(await response.arrayBuffer());
    if(runtime.FS?.writeFile) runtime.FS.writeFile('/'+name,bytes);
    else if(runtime.FS_createDataFile) runtime.FS_createDataFile('/',name,bytes,true,false);
    else throw Error('Writable WASM filesystem unavailable');
  }
  await mount('tokens.txt',tokensUrl);
  await mount('model.onnx',modelUrl);
  recognizer=new OfflineRecognizer({featConfig:{sampleRate:16000,featureDim:80},modelConfig:{nemoCtc:{model:'/model.onnx'},tokens:'/tokens.txt',numThreads:1,provider:'cpu',debug:0},decodingMethod:'greedy_search'},runtime);
}
self.onmessage=async ({data})=>{
  if(busy){self.postMessage({id:data.id,error:'Worker busy'});return;}
  busy=true;
  try{
    if(data.type==='load'){await load(data);self.postMessage({id:data.id,ready:true});}
    else if(data.type==='decode'){
      if(!recognizer) throw Error('Recognizer not ready');
      if(!(data.samples instanceof Float32Array)||!data.samples.length||data.sampleRate!==16000) throw Error('Expected 16 kHz Float32 PCM');
      const stream=recognizer.createStream();
      try{
        const start=performance.now();
        stream.acceptWaveform(16000,data.samples);
        recognizer.decode(stream);
        self.postMessage({id:data.id,text:recognizer.getResult(stream).text,seconds:(performance.now()-start)/1000});
      }finally{stream.free();}
    }else throw Error('Unknown request');
  }catch(error){self.postMessage({id:data.id,error:String(error),stack:error?.stack});}
  finally{busy=false;}
};
