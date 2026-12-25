// node tools/render.mjs outdir W H fps worker workers [t0 t1] : clean 3D plate as numbered JPEGs. Safe to stop and restart (skips finished frames).
import fs from "node:fs"; import { open } from "./shot.mjs"; import { DUR } from "../assets/timing.js";
const [out, W, H, fps, k, n, a, b] = process.argv.slice(2).map((x, i) => i ? +x : x); fs.mkdirSync(out, { recursive: true });
const i0 = Math.round((a || 0) * fps), i1 = Math.round((b || DUR) * fps); let s = null, c = 0;
for (let i = i0; i < i1; i++) { if (i % n !== k) continue; const f = `${out}/${String(i).padStart(5, "0")}.jpg`; if (fs.existsSync(f)) continue; if (!s || c++ > 260) { if (s) await s.close(); s = await open(W, H); c = 0; }
  const d = await s.p.evaluate((t) => { film.draw(t); return document.querySelector("canvas").toDataURL("image/jpeg", 0.96); }, i / fps); fs.writeFileSync(f + ".tmp", Buffer.from(d.split(",")[1], "base64")); fs.renameSync(f + ".tmp", f); }
if (s) await s.close(); console.log("done", k);
