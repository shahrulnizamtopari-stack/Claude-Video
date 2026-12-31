// node cover.cjs [a b ...] -> cover-a.jpg ... (1080x1920)
const {chromium}=require('playwright'),path=require('path');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});
for(const v of process.argv.length>2?process.argv.slice(2):['a','b']){const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,'cover.html')+'?v='+v);await p.waitForSelector('body[data-ready]',{timeout:20000});await p.screenshot({path:path.join(__dirname,`cover-${v}.jpg`),type:'jpeg',quality:94});}
await b.close()})();
