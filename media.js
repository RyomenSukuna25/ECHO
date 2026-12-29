let active=null, epoch=0;
export function cancelExtraction(){epoch++;active?.terminate();active=null}
export async function extractTrack(blob,format,report=()=>{},range={}){
 if(!['mp3','wav'].includes(format))throw Error('Unknown output format.');
 if(blob.size>150*1024*1024)throw Error('File exceeds the 150 MB preview safety limit. Use a shorter clip.');
 const start=Number(range.start||0),end=range.end==null||range.end===''?null:Number(range.end);
 if(!Number.isFinite(start)||start<0||(end!==null&&(!Number.isFinite(end)||end<=start)))throw Error('Choose a valid start and end time.');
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
  const args=['-i','source',...(start?['-ss',String(start)]:[]),...(end!==null?['-t',String(end-start)]:[]),'-map','0:a:0','-vn','-map_metadata','-1',...(format==='mp3'?['-c:a','libmp3lame','-q:a','2']:['-c:a','pcm_s16le']),output];
  report('Extracting soundtrack…');
  const code=await ff.exec(args,180000);check();
  if(code!==0)throw Error('No supported audio track found, or conversion could not complete.');
  const data=await ff.readFile(output);check();
  if(!(data instanceof Uint8Array)||data.byteLength<44)throw Error('Empty audio output.');
  return new Blob([data],{type:format==='mp3'?'audio/mpeg':'audio/wav'});
 }finally{if(ff)ff.terminate();if(active===ff)active=null}
}

export async function inspectTrack(blob){
 if(blob.size>150*1024*1024)throw Error('File exceeds 150 MB limit.');
 const ticket=++epoch;let ff;const lines=[];const check=()=>{if(ticket!==epoch)throw Error('Cancelled')};
 try{const {FFmpeg}=await import('./vendor/ffmpeg/index.js');check();ff=new FFmpeg();active=ff;ff.on('log',({message})=>{if(lines.length<500)lines.push(message)});await ff.load({coreURL:new URL('./vendor/core/ffmpeg-core.js',import.meta.url).href,wasmURL:new URL('./vendor/core/ffmpeg-core.wasm',import.meta.url).href});check();await ff.writeFile('source',new Uint8Array(await blob.arrayBuffer()));check();const code=await ff.exec(['-i','source','-t','0.1','-map','0:a:0','-f','null','-'],30000);check();if(code!==0)throw Error('No readable audio track.');const tags={};for(const line of lines){const m=line.match(/^\s*(title|artist|album|album_artist)\s*:\s*(.+)$/i);if(m&&!tags[m[1].toLowerCase()])tags[m[1].toLowerCase()]=m[2].trim().slice(0,300)}return tags;
 }finally{if(ff)ff.terminate();if(active===ff)active=null}
}
