// node tools/test.cjs outdir "js expression;name" ... : quick stills of single 3D shots
const {chromium}=require("playwright"),fs=require("fs"),path=require("path"),root=path.resolve(__dirname,"..");
(async()=>{const[out,...L]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on("pageerror",e=>console.log("ERR",e.message));p.on("console",m=>m.type()=="error"&&console.log("CON",m.text().slice(0,900)));
await p.route("http://x/**",r=>{const f=path.join(root,decodeURIComponent(new URL(r.request().url()).pathname));if(!fs.existsSync(f))return r.fulfill({status:404,body:""});r.fulfill({body:fs.readFileSync(f),contentType:{".js":"text/javascript",".html":"text/html",".json":"application/json",".jpg":"image/jpeg"}[path.extname(f)]||"application/octet-stream"})});
await p.goto("http://x/boards/test.html");await p.waitForFunction(()=>window.ready,null,{timeout:60000});
for(const l of L){const[e,n]=l.split("::");const ms=await p.evaluate(e=>{const{M,D,T}=X;const a=performance.now();eval(e);const g=c.getContext("webgl2");g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));return performance.now()-a},e);console.log(n,Math.round(ms)+"ms");await p.locator("#c").screenshot({path:`${out}/${n}.png`})}
await b.close()})();
