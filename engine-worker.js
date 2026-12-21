// Isolate the multilingual runtime upgrade from the verified English path.
let current,key;
const modules=new Map();
function precision(language){
  return 'q8';
}
async function model(id,language){
  const dtype=precision(language), version=['hindi','marathi'].includes(language)?'3.7.2':'3.0.0', nextKey=id+':'+dtype+':'+version;
  if(current&&key===nextKey)return current;
  if(current){await current.dispose();current=null;key=null}
  if(!modules.has(version))modules.set(version,import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@'+version));
  const {pipeline,env}=await modules.get(version);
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
    if(m.language)options.language=({hindi:'hi',marathi:'mr'})[m.language]||m.language;
    if(['hindi','marathi'].includes(m.language)){
      const config=p.model.generation_config;
      console.info('ECHO language diagnostic',options.language,JSON.stringify(config?.lang_to_id?.['<|'+options.language+'|>']),JSON.stringify(config?.task_to_id),JSON.stringify(config?.forced_decoder_ids));
    }
    const out=await p(new Float32Array(m.pcm),options);
    self.postMessage({type:'result',text:out.text??'',chunks:out.chunks??[]});
  }catch(e){self.postMessage({type:'error',message:e?.message??String(e)})}
};
