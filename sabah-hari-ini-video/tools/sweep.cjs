// node tools/sweep.cjs t0 t1 [fps]  -> runs renderAt on every frame at low scale and reports any error (no images). Run before final.cjs.
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"); const root = path.resolve(__dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => {
  const [t0, t1, fps = 30] = process.argv.slice(2).map(Number);
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname)); if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "nf" }); r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }); });
  await p.goto("http://local/index.html?scale=0.1"); await p.waitForSelector("body[data-ready]", { timeout: 120000 });
  const bad = await p.evaluate(([a, z, f]) => { const e = []; window.__g.render = () => {}; let n = 0; for (let i = Math.round(a * f); i < Math.round(z * f); i++) { n++; try { window.__renderAt(i / f); } catch (x) { e.push((i / f).toFixed(2) + " " + x.message.slice(0, 90)); } } return { n, errors: e.length, first: e.slice(0, 5) }; }, [t0, t1, fps]);
  console.log(JSON.stringify(bad)); await b.close(); process.exit(bad.errors ? 1 : 0);
})();
