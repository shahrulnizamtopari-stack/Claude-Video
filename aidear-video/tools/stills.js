// node tools/stills.js outdir [names]
const{chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const root=path.join(__dirname,'..');
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':{'.js':'text/javascript','.html':'text/html','.woff2':'font/woff2','.png':'image/png','.jpg':'image/jpeg'}[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>m.type()=='error'&&console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto(`http://localhost:${srv.address().port}/index.html`);await p.waitForFunction('window.ready',null,{timeout:15000});
 const out=process.argv[2];fs.mkdirSync(out,{recursive:true});const N=process.argv[3]?process.argv[3].split(','):await p.evaluate('NAMES');
 for(const n of N){const t=Date.now();const d=await p.evaluate(n=>{draw(n);return document.getElementById('c').toDataURL('image/jpeg',.93)},n);fs.writeFileSync(`${out}/${n}.jpg`,Buffer.from(d.split(',')[1],'base64'));console.log(n,Date.now()-t)}
 await b.close();srv.close()});
