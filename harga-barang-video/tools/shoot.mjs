// usage: node shoot.mjs <explainer-video repo> [panel numbers...]
import {createRequire} from 'node:module';import path from 'node:path';import {fileURLToPath} from 'node:url';
const R=path.resolve(process.argv[2]),P=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const {startStaticServer}=await import(R+'/core/render/server.mjs');const {chromium}=createRequire('/')('playwright');
const want=process.argv.slice(3).map(Number);const list=want.length?want:[...Array(12)].map((_,i)=>i+1);
const srv=await startStaticServer({rootDir:R,extraMount:P});
const b=await chromium.launch({args:['--enable-webgl','--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader']});
const work=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:.5});
 p.on('pageerror',e=>console.log('ERR',e.message));p.on('response',r=>{if(r.status()>=400)console.log(r.status(),r.url())});
 await p.goto(`${srv.baseUrl}/external/boards/scene.html?aspect=9%3A16&capture=1`);await p.waitForFunction(()=>typeof window.seekTo==='function',null,{timeout:40000});
 while(list.length){const n=list.shift();await p.evaluate(t=>window.seekTo(t),n-1+.01);await p.screenshot({path:`${P}/boards/frame-${String(n).padStart(2,'0')}.jpg`,type:'jpeg',quality:88});}};
await Promise.all([work(),work()]);await b.close();process.exit(0);
