// node tools/render.mjs outdir W H fps worker workers [t0 t1] : clean 3D plate as numbered JPEGs. Safe to stop and restart (skips finished frames). "t:1.5,8" as fps renders single times.
import fs from "node:fs"; import { open } from "./shot.mjs"; import { DUR } from "../assets/timing.js";
const [out, W, H, fps, k, n, a, b] = process.argv.slice(2).map((x, i) => (i === 0 || String(x).startsWith("t:") ? x : +x)); fs.mkdirSync(out, { recursive: true }); let s = null, c = 0;
const list = typeof fps === "string" ? fps.slice(2).split(",").map((t) => [+t, `${out}/f_${(+t).toFixed(2).padStart(5, "0")}.jpg`]) : Array.from({ length: Math.round((b || DUR) * fps) - Math.round((a || 0) * fps) }, (_, i) => i + Math.round((a || 0) * fps)).map((i) => [i / fps, `${out}/${String(i).padStart(5, "0")}.jpg`]);
let i = -1; for (const [t, f] of list) { i++; if (i % n !== k || (typeof fps !== "string" && fs.existsSync(f))) continue; if (!s || c++ > 260) { if (s) await s.close(); s = await open(W, H); c = 0; }
  const t0 = Date.now(), d = await s.p.evaluate((t) => { const s = film.draw(t); return [s.id, document.querySelector("canvas").toDataURL("image/jpeg", 0.96)]; }, t); fs.writeFileSync(f + ".tmp", Buffer.from(d[1].split(",")[1], "base64")); fs.renameSync(f + ".tmp", f); if (typeof fps === "string") console.log(d[0], t, Date.now() - t0, "ms"); }
if (s) await s.close(); console.log("done", k);
