// Capture storyboard panels. usage: node tools/shoot.mjs [panel numbers...]   (all 12 when empty)
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';import {fileURLToPath} from 'node:url';
const P=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');const {chromium}=createRequire('/')('playwright');
const TYPE={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const f=path.join(P,path.normalize(decodeURIComponent(new URL(q.url,'http://x').pathname)));
 if(!f.startsWith(P+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile()){r.writeHead(404);return r.end();}
 r.writeHead(200,{'Content-Type':TYPE[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);});
await new Promise(ok=>srv.listen(0,'127.0.0.1',ok));const base=`http://127.0.0.1:${srv.address().port}`;
const list=process.argv.length>2?process.argv.slice(2).map(Number):[...Array(12)].map((_,i)=>i+1);let bad=0;
const b=await chromium.launch({args:['--enable-webgl','--ignore-gpu-blocklist','--use-gl=angle','--use-angle=swiftshader']});
const work=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:.5});
 p.on('pageerror',e=>{bad++;console.log('ERR',e.message)});p.on('response',r=>{if(r.status()>=400&&!r.url().endsWith('favicon.ico')){bad++;console.log(r.status(),r.url())}});
 await p.goto(`${base}/boards/scene.html?aspect=9%3A16&capture=1`);await p.waitForFunction(()=>typeof window.seekTo==='function',null,{timeout:40000});
 while(list.length){const n=list.shift();await p.evaluate(t=>window.seekTo(t),n-1+.01);await p.screenshot({path:`${P}/boards/frame-${String(n).padStart(2,'0')}.jpg`,type:'jpeg',quality:88});}};
await Promise.all([work(),work()]);await b.close();srv.close();process.exit(bad?1:0);
