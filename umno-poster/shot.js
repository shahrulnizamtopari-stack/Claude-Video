const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1092,height:1440},deviceScaleFactor:+process.argv[2]});
await p.goto('file://'+process.cwd()+'/poster.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:process.argv[3]});await b.close();})();
