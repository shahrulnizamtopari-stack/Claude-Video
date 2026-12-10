// node tools/snapr.cjs out_prefix t1 t2 ...  -> stills of index.html at times; serves files from disk (no server)
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".woff2": "font/woff2", ".jpg": "image/jpeg", ".png": "image/png", ".mp3": "audio/mpeg", ".wav": "audio/wav" };
(async () => {
  const [pre, ...ts] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.route("http://proj.local/**", (r) => { const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) return r.fulfill({ status: 404, body: "" });
    r.fulfill({ status: 200, body: fs.readFileSync(f), contentType: TYPES[path.extname(f)] || "application/octet-stream" }); });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  p.on("console", (m) => m.type() === "error" && console.log("console:", m.text()));
  await p.goto("http://proj.local/index.html");
  await p.waitForFunction(() => window.__renderAt, null, { timeout: 120000 });
  for (const t of ts) { await p.evaluate((t) => window.__renderAt(+t), t); await p.waitForTimeout(80); await p.screenshot({ path: `${pre}-${t}.png` }); }
  await b.close();
})();
