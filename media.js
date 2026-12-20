let active=null, epoch=0;
export function cancelExtraction(){epoch++;active?.terminate();active=null}
export async function extractTrack(blob,format,report=()=>{}){
 if(!['mp3','wav'].includes(format))throw Error('Unknown output format.');
 if(blob.size>150*1024*1024)throw Error('File exceeds the 150 MB preview safety limit. Use a shorter clip.');
 const ticket=++epoch;let ff;
 const check=()=>{if(ticket!==epoch)throw Error('Cancelled')};
 try{
  report('Loading local media engine…');
  const {FFmpeg}=await import('./vendor/ffmpeg/index.js');check();
  ff=new FFmpeg();active=ff;
  ff.on('progress',({progress})=>report('Extracting soundtrack…',progress*100));
  await ff.load({coreURL:new URL('./vendor/core/ffmpeg-core.js',import.meta.url).href,wasmURL:new URL('./vendor/core/ffmpeg-core.wasm',import.meta.url).href});check();
  report('Reading your file…');
  const input=new Uint8Array(await blob.arrayBuffer());check();
  await ff.writeFile('source',input);check();
  const output='soundtrack.'+format;
  const args=['-i','source','-map','0:a:0','-vn','-map_metadata','-1',...(format==='mp3'?['-c:a','libmp3lame','-q:a','2']:['-c:a','pcm_s16le']),output];
  report('Extracting soundtrack…');
  const code=await ff.exec(args,180000);check();
  if(code!==0)throw Error('No supported audio track found, or conversion could not complete.');
  const data=await ff.readFile(output);check();
  if(!(data instanceof Uint8Array)||data.byteLength<44)throw Error('Empty audio output.');
  return new Blob([data],{type:format==='mp3'?'audio/mpeg':'audio/wav'});
 }finally{if(ff)ff.terminate();if(active===ff)active=null}
}
