// node tools/orang_shots.mjs outdir  -> stills of the man in every pose
import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const {chromium}=createRequire('/')('playwright'); const root=path.resolve(import.meta.dirname,'..'),out=process.argv[2];
const mt={'.js':'text/javascript','.html':'text/html','.glb':'model/gltf-binary'};
const sv=http.createServer((q,a)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0])); if(!f.startsWith(root)||!fs.existsSync(f)){a.writeHead(404);return a.end()} a.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'}); fs.createReadStream(f).pipe(a)}).listen(0,'127.0.0.1');
await new Promise(r=>sv.on('listening',r)); const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}); const p=await b.newPage({viewport:{width:480,height:800}}); p.on('console',m=>console.log(m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${sv.address().port}/orang.html`); await p.waitForFunction('window.ready',null,{timeout:60000});
for(const [n,c] of [['a1','"rest",0'],['a2','"rest",50'],['a3','"rest",90'],['a4','"rest",180'],['b1','"tiang",150'],['b2','"atap",205'],['b3','"jongkok",140'],['b4','"tiang",165,1.9,1.25']]){ await p.evaluate(`show(${c})`); await p.screenshot({path:`${out}/${n}.png`}) }
await b.close(); sv.close();
