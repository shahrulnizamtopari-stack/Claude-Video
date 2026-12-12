// node tools/stills.cjs out_prefix t1 t2 ...  -> 540x960 JPEG stills of index.html at those times (no server needed)
// FULL=1: 1080x1920 PNG. HIDEUI=1: hide the overlay layer (cover backgrounds).
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".css": "text/css", ".svg": "image/svg+xml" };
(async () => {
  const [pre, ...ts] = process.argv.slice(2);
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: process.env.FULL ? 1 : 0.5 });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "nf" });
    r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }); });
  await p.goto("http://local/index.html?" + (process.env.FULL ? "" : "scale=0.5&") + (process.env.QS || ""));
  await p.waitForSelector("body[data-ready]", { timeout: 120000 }); await p.evaluate(() => document.fonts.ready);
  if (process.env.HIDEUI) await p.addStyleTag({ content: "#ui{display:none!important}" });
  if (process.env.HIDEOV) await p.addStyleTag({ content: "#ov,#flash,.glitch{display:none!important}" });
  for (const t of ts) { await p.evaluate((t) => window.__renderAt(t), +t); if (process.env.QS) console.log(t, JSON.stringify(await p.evaluate(() => window.__head))); await p.screenshot(process.env.FULL ? { path: `${pre}-${t}.png` } : { path: `${pre}-${t}.jpg`, type: "jpeg", quality: 85 }); }
  await b.close();
})();
