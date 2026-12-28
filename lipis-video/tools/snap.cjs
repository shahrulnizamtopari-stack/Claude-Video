// node tools/snap.cjs outdir scale workers t1 t2 ... : stills of the whole film, split over a few browsers. scale 1 = finished size
const {chromium}=require("playwright"),fs=require("fs"),path=require("path"),root=path.resolve(__dirname,"..");const MT={".js":"text/javascript",".html":"text/html",".json":"application/json",".jpg":"image/jpeg",".png":"image/png",".woff2":"font/woff2"};
(async()=>{const[out,sc,nw,...ts]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});let i=0;
await Promise.all(Array.from({length:+nw},async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on("pageerror",e=>console.log("ERR",e.message));p.on("console",m=>m.type()=="error"&&console.log("CON",m.text().slice(0,500)));
await p.addInitScript(s=>{window.__hyperframes={getVariables:()=>({previewScale:s})}},+sc);
await p.route("http://x/**",r=>{const f=path.join(root,decodeURIComponent(new URL(r.request().url()).pathname));if(!fs.existsSync(f))return r.fulfill({status:404,body:""});r.fulfill({body:fs.readFileSync(f),contentType:MT[path.extname(f)]||"application/octet-stream"})});
await p.goto("http://x/index.html");await p.waitForFunction(()=>window.__renderAt,null,{timeout:80000});
while(i<ts.length){const t=ts[i++];await p.evaluate(t=>window.__renderAt(+t),t);await p.screenshot({path:`${out}/${String((+t).toFixed(2)).padStart(5,"0")}.jpg`,type:"jpeg",quality:92})}await b.close()}))})();
