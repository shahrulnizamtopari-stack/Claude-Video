import {removeBackground} from '@imgly/background-removal-node'; import fs from 'fs'; import {pathToFileURL} from 'url';
const [,,a,b]=process.argv; const r=await removeBackground(pathToFileURL(a).href,{model:'medium',output:{format:'image/png'}}); fs.writeFileSync(b,Buffer.from(await r.arrayBuffer())); console.log(b);
