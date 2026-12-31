#!/bin/bash
# storyboard frames + boards/storyboard.jpg
cd "$(dirname "$0")/.."; rm -f boards/frame-*.jpg; T=(2.6 5.7 8.6 10.9 14.75 17.3 19.4 22.7 25.3 27.4 29.8 32.6 36.1 40.2 44.1 45.95 49.6 55.4)
for w in 0 1 2; do node tools/stills.cjs boards/frame "${T[@]:$((w*6)):6}" & done; wait
node -e 'const{chromium}=require("playwright");(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1940,height:1000}});await p.goto("file://"+process.cwd()+"/boards/storyboard.html");await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:"boards/storyboard.jpg",type:"jpeg",quality:88,fullPage:true});await b.close()})()'
