// node tools/snap.cjs out_prefix t1 t2 ...  -> stills of index.html at times (serves files from disk)
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".jpg": "image/jpeg", ".png": "image/png", ".woff2": "font/woff2", ".mp3": "audio/mpeg", ".wav": "audio/wav" };
(async () => {
  const [pre, ...ts] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.route("http://local.test/**", (r) => { const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) return r.fulfill({ status: 404, body: "nf" });
    r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": MIME[path.extname(f)] || "application/octet-stream" } }); });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  p.on("requestfailed", (r) => console.log("fail", r.url())); p.on("response", (r) => r.status() >= 400 && console.log("404", r.url()));
  await p.goto("http://local.test/index.html");
  await p.waitForFunction(() => window.__renderAt, null, { timeout: 90000 });
  for (const t of ts) { await p.evaluate((t) => window.__renderAt(+t), t); await p.waitForTimeout(60); await p.screenshot({ path: `${pre}-${t}.png` }); }
  await b.close();
})();
