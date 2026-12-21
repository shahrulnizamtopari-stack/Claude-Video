const {chromium}=require('playwright');
(async()=>{const [f,scale,out]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:1800},deviceScaleFactor:+scale});
await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:out,type:out.endsWith('.jpg')?'jpeg':'png',...(out.endsWith('.jpg')?{quality:93}:{})});await b.close();})();
