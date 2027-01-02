#!/bin/bash
# storyboard frames (late in every shot) + boards/storyboard.jpg
cd "$(dirname "$0")/.."; rm -f boards/frame-*.jpg
T=($(node -e 'global.window={};require("./assets/story.js");const s=window.STORY;console.log(s.S.map((a,i)=>Math.min((s.S[i+1]??s.DUR)-.3,Math.max(...s.K[i])+.95).toFixed(2)).join(" "))'))
N=${#T[@]}; for w in 0 1 2; do node tools/stills.cjs boards/frame "${T[@]:$((w*(N+2)/3)):$(((w+1)*(N+2)/3-w*(N+2)/3))}" & done; wait
echo "const T=[$(printf '"%s",' "${T[@]}")]" > boards/times.js
node -e 'const{chromium}=require("playwright");(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1940,height:1000}});await p.goto("file://"+process.cwd()+"/boards/storyboard.html");await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:"boards/storyboard.jpg",type:"jpeg",quality:88,fullPage:true});await b.close()})()'
