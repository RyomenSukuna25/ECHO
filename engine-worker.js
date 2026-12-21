// Keep the previously verified English path small. Test unquantized multilingual
// decoding against the same real speech fixtures before any Pages release.
let current,key,modulePromise;
function precision(language){
  return ['hindi','marathi'].includes(language) ? 'fp32' : 'q8';
}
async function model(id,language){
  const dtype=precision(language), nextKey=id+':'+dtype;
  if(current&&key===nextKey)return current;
  if(current){await current.dispose();current=null;key=null}
  const {pipeline,env}=await(modulePromise??=import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.0.0'));
  env.allowLocalModels=false;
  env.useBrowserCache=true;
  if(env.backends?.onnx?.wasm)env.backends.onnx.wasm.numThreads=1;
  current=await pipeline('automatic-speech-recognition',id,{device:'wasm',dtype,progress_callback:p=>self.postMessage({type:'progress',status:p.status,file:p.file,progress:p.progress})});
  key=nextKey;
  return current;
}
self.onmessage=async({data:m})=>{
  try{
    const p=await model(m.model,m.language);
    if(m.type==='prepare'){self.postMessage({type:'ready'});return}
    self.postMessage({type:'processing'});
    const options={chunk_length_s:30,stride_length_s:5,return_timestamps:true,task:'transcribe'};
    if(m.language)options.language=m.language;
    const out=await p(new Float32Array(m.pcm),options);
    self.postMessage({type:'result',text:out.text??'',chunks:out.chunks??[]});
  }catch(e){self.postMessage({type:'error',message:e?.message??String(e)})}
};
