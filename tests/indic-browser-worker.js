/* Experimental local Sherpa-ONNX 2.0.4 worker; not production-routed. */
let runtime, recognizer, busy=false;
async function load({runtimeUrl,modelUrl,tokensUrl}) {
  if(runtime) throw Error('Use a new worker for each model');
  const base=new URL(runtimeUrl,self.location.href);
  if(base.origin!==self.location.origin) throw Error('Runtime must be same-origin');
  const stage=(name,detail='')=>console.log('ECHO_BROWSER_STAGE',name,detail);
  let ready, rejectReady;
  const initialized=new Promise((resolve,reject)=>{ready=resolve;rejectReady=reject;});
  const config={locateFile:name=>{const url=new URL(name,base).href;stage('locateFile',url);return url;},onRuntimeInitialized:()=>{stage('runtime initialized');ready(self.Module);},onAbort:reason=>{stage('abort',String(reason));rejectReady(Error(String(reason)));},print:text=>stage('stdout',text),printErr:text=>stage('stderr',text)};
  self.Module=config;
  stage('import start');
  // The browser distribution may expose a factory or a classic Module object.
  importScripts(new URL('sherpa-onnx-wasm-web.js',base).href);
  stage('import complete',JSON.stringify({module:typeof Module,sherpaFactory:typeof self.SherpaOnnx,createModule:typeof self.createModule,createSherpaOnnxModule:typeof self.createSherpaOnnxModule,globals:Object.keys(self).filter(k=>/module|sherpa/i.test(k))}));
  const factory=[typeof Module==='function'?Module:null,self.SherpaOnnx,self.createModule,self.createSherpaOnnxModule].find(x=>typeof x==='function');
  if(factory){stage('factory start',factory.name);runtime=await factory(config);}
  else {stage('classic callback wait');runtime=await Promise.race([initialized,new Promise((_,reject)=>setTimeout(()=>reject(Error('Classic runtime callback missing after 45s')),45000))]);}
  stage('runtime ready');
  importScripts(new URL('sherpa-onnx-asr.js',base).href);
  if(typeof OfflineRecognizer!=='function') throw Error('OfflineRecognizer unavailable');
  async function mount(name,url){
    const resolved=new URL(url,self.location.href);
    if(resolved.origin!==self.location.origin) throw Error('Test assets must be same-origin');
    stage('fetch start',name);
    const response=await fetch(resolved);
    if(!response.ok) throw Error('Asset HTTP '+response.status);
    const bytes=new Uint8Array(await response.arrayBuffer());
    stage('fetch complete',name+' '+bytes.length);
    if(runtime.FS?.writeFile) runtime.FS.writeFile('/'+name,bytes);
    else if(runtime.FS_createDataFile) runtime.FS_createDataFile('/',name,bytes,true,false);
    else throw Error('Writable WASM filesystem unavailable');
  }
  await mount('tokens.txt',tokensUrl);
  await mount('model.onnx',modelUrl);
  stage('recognizer start');
  recognizer=new OfflineRecognizer({featConfig:{sampleRate:16000,featureDim:80},modelConfig:{nemoCtc:{model:'/model.onnx'},tokens:'/tokens.txt',numThreads:1,provider:'cpu',debug:0},decodingMethod:'greedy_search'},runtime);
  stage('recognizer ready');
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
