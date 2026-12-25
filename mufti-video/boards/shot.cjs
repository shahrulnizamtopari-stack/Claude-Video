const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2245,height:1000},deviceScaleFactor:1.5});
await p.goto('file://'+__dirname+'/storyboard.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:__dirname+'/storyboard.png',fullPage:true});await b.close()})()
