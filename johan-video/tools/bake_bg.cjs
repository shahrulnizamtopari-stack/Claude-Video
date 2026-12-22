// Bake the darkened, tinted backgrounds (assets/bg/N.jpg -> assets/bg/gN.jpg) so the render needs no blend modes.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const D=path.join(__dirname,'../assets/bg');
// out: [source, saturate, brightness, tint, tintOpacity, extra image css]
const B={1:[1,.35,.66,'#1b3a8f',.6],2:[2,.6,.62,'#1b3a8f',.5],3:[3,.35,.95,'#1b3a8f',.55],4:[4,.35,.8,'#1b3a8f',.55],
 5:[1,.2,.6,'#a01c28',.8,'transform:scale(1.5);transform-origin:50% 22%'],6:[6,.4,.8,'#1b3a8f',.55],
 7:[4,.2,.85,'#a01c28',.85,'transform:scaleX(-1)'],8:[8,1,1.15,'#000',0]};
(async()=>{const b=await chromium.launch();await Promise.all(Object.entries(B).map(async([o,[s,sa,br,t,op,x]])=>{
 const p=await b.newPage({viewport:{width:1188,height:2112}});
 const src='data:image/jpeg;base64,'+fs.readFileSync(`${D}/${s}.jpg`).toString('base64');
 await p.setContent(`<body style="margin:0;background:#04070f;overflow:hidden"><div style="position:absolute;inset:0;isolation:isolate;overflow:hidden"><img src="${src}" style="width:1188px;height:2112px;filter:saturate(${sa}) brightness(${br});${x||''}"><div style="position:absolute;inset:0;background:${t};mix-blend-mode:color;opacity:${op}"></div></div><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,7,16,.7) 0,rgba(4,7,16,.4) 24%,rgba(4,7,16,.4) 58%,rgba(4,7,16,.8) 75%,rgba(4,7,16,.68) 100%)"></div>`);
 await p.waitForTimeout(300);await p.screenshot({path:`${D}/g${o}.jpg`,type:'jpeg',quality:92});}));await b.close()})();
