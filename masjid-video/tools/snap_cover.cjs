// node tools/snapr.cjs out_prefix t1 t2 ... -> stills of index.html at times (files served via page.route, no server)
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, ".."), MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".mp3": "audio/mpeg", ".wav": "audio/wav" };
(async () => {
  const [pre, ...ts] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message)); p.on("console", (m) => m.type() === "error" && console.log("console:", m.text())); p.on("requestfailed", (r) => console.log("fail", r.url())); p.on("response", (r) => r.status() >= 400 && console.log("404", r.url()));
  await p.route("http://local/**", (r) => { const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({ status: 404, body: "" }); r.fulfill({ status: 200, contentType: MIME[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) }); });
  await p.goto("http://local/index.html"); await p.addStyleTag({ content: "#cap,.chip,.hud{visibility:hidden!important}" }); await p.waitForFunction(() => window.__renderAt, null, { timeout: 120000 });
  for (const t of ts) { await p.evaluate((t) => window.__renderAt(+t), t); await p.waitForTimeout(60); await p.screenshot({ path: `${pre}-${t}.png` }); }
  await b.close();
})();
