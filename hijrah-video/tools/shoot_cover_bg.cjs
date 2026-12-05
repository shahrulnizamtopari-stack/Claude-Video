// node tools/shoot_cover_bg.cjs [t] -> boards/cover-bg.png: film still with captions and titles hidden
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, ".."), MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => { const t = +(process.argv[2] || 12.6);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
  await p.addInitScript(() => { window.__hyperframes = { getVariables: () => ({ previewScale: 2, layer: 0 }) }; });
  await p.route("http://local/**", (r) => { const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({ status: 404, body: "" }); r.fulfill({ status: 200, contentType: MIME[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) }); });
  await p.goto("http://local/index.html"); await p.waitForFunction(() => window.__renderAt, null, { timeout: 120000 });
  await p.addStyleTag({ content: "#cap,#hook,.h2h,.slam,.title,.hypo{visibility:hidden!important}" });
  await p.evaluate((t) => window.__renderAt(t), t); await p.waitForTimeout(100);
  await p.screenshot({ path: path.join(ROOT, "boards/cover-bg.png") }); await b.close(); })();
