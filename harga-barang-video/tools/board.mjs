// boards/storyboard.html -> boards/storyboard.jpg
import {createRequire} from 'node:module';import path from 'node:path';import {fileURLToPath} from 'node:url';
const B=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../boards');const {chromium}=createRequire('/')('playwright');
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1860,height:1000}});await p.goto('file://'+B+'/storyboard.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:B+'/storyboard.jpg',type:'jpeg',quality:86,fullPage:true});await b.close();
