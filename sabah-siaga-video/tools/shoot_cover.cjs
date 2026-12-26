// node tools/shoot_cover.cjs -> cover.jpg (1080x1920): the hook frame without captions
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, ".."), MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.route("http://local/**", (r) => { const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname)); if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "" });
    r.fulfill({ status: 200, contentType: MIME[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) }); });
  await p.goto("http://local/index.html"); await p.waitForSelector("body[data-ready]", { timeout: 90000 }); await p.addStyleTag({ content: "#cap{display:none!important}" });
  await p.evaluate(() => window.__renderAt(4.0)); await p.screenshot({ path: path.join(ROOT, "cover.jpg"), type: "jpeg", quality: 92 }); await b.close(); })();
