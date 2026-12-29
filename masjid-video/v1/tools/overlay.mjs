// node tools/overlay.mjs outdir from to [step] : transparent PNG text frames (frame numbers at 30 fps); "t:12.5,20" draws single times
import { createRequire } from "node:module"; import fs from "node:fs"; import { serve } from "./shot.mjs"; const { chromium } = createRequire(import.meta.url)("playwright");
const [out, a, b, st] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const s = await serve(), br = await chromium.launch(), p = await br.newPage({ viewport: { width: 1080, height: 1920 } }); p.on("pageerror", (e) => console.log("ERR", e.message)); await p.goto(`http://127.0.0.1:${s.address().port}/overlay.html`); await p.waitForFunction("window.ready");
const snap = async (t, f) => { await p.evaluate((x) => setT(x), t); await p.screenshot({ path: f, omitBackground: true }); };
if (a.startsWith("t:")) for (const t of a.slice(2).split(",").map(Number)) await snap(t, `${out}/o_${t.toFixed(1).padStart(5, "0")}.png`); else for (let i = +a; i < +b; i += +(st || 1)) { const f = `${out}/${String(i).padStart(5, "0")}.png`; if (!fs.existsSync(f)) await snap(i / 30, f); }
await br.close(); s.close();
