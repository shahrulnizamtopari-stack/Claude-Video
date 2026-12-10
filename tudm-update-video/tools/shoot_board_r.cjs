const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const ROOT = process.argv[2];
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1800, height: 1000 } });
  await p.route("http://proj.local/**", (r) => { const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "" }); r.fulfill({ status: 200, body: fs.readFileSync(f), contentType: f.endsWith(".html") ? "text/html" : f.endsWith(".png") ? "image/png" : "font/woff2" }); });
  await p.goto("http://proj.local/boards/storyboard.html"); await p.waitForTimeout(1500); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(ROOT, "boards/storyboard.png"), fullPage: true }); await b.close(); })();
