// Inspect the exact qualified npm distribution before selecting a browser loader.
const fs = require('node:fs');
const path = require('node:path');
const entry = require.resolve('sherpa-onnx');
let root = path.dirname(entry);
while (!fs.existsSync(path.join(root,'package.json'))) {
  const parent=path.dirname(root);
  if(parent===root) throw Error('Package root not found');
  root=parent;
}
const pkg=JSON.parse(fs.readFileSync(path.join(root,'package.json'),'utf8'));
console.log('ECHO_BROWSER_PACKAGE',JSON.stringify({entry:path.relative(root,entry),name:pkg.name,version:pkg.version,main:pkg.main,browser:pkg.browser,exports:pkg.exports}));
function scan(dir) {
  for(const item of fs.readdirSync(dir,{withFileTypes:true})) {
    if(item.name==='node_modules') continue;
    const p=path.join(dir,item.name);
    if(item.isDirectory()) scan(p);
    else if(/\.(js|mjs|cjs|wasm|data)$/.test(item.name)) {
      const info={file:path.relative(root,p),bytes:fs.statSync(p).size};
      if(/\.(js|mjs|cjs)$/.test(item.name)) {
        const s=fs.readFileSync(p,'utf8');
        Object.assign(info,{nodeRequire:/require\s*\(/.test(s),importScripts:s.includes('importScripts'),webEnvironment:s.includes('ENVIRONMENT_IS_WEB'),workerEnvironment:s.includes('ENVIRONMENT_IS_WORKER'),exportsFS:s.includes('FS_writeFile')||s.includes('Module["FS"]'),offlineRecognizer:s.includes('OfflineRecognizer')});
      }
      console.log('ECHO_BROWSER_ASSET',JSON.stringify(info));
    }
  }
}
scan(root);


 // Inspect concrete loader boundaries to determine whether a worker shim is feasible.
 for (const name of ['index.js','sherpa-onnx-wasm-nodejs.js','sherpa-onnx-asr.js']) {
   const source=fs.readFileSync(path.join(root,name),'utf8');
   for(const marker of ['module.exports','ENVIRONMENT_IS_NODE','ENVIRONMENT_IS_WORKER','FS_writeFile','createOfflineRecognizer','locateFile','onRuntimeInitialized','require(']) {
     const i=source.indexOf(marker);
     if(i>=0) console.log('ECHO_LOADER_BOUNDARY',JSON.stringify({name,marker,excerpt:source.slice(Math.max(0,i-100),i+350)}));
   }
 }
