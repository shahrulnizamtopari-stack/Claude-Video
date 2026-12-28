const { chromium } = require("playwright"), path = require("path");
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2000, height: 1000 }, deviceScaleFactor: 2 });
  p.on("pageerror", e => console.log("ERR", e.message)); p.on("requestfailed", r => console.log("MISS", r.url()));
  await p.goto("file://" + path.resolve(__dirname, "../boards/storyboard.html")); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  await p.screenshot({ path: path.resolve(__dirname, "../boards/storyboard.png"), fullPage: true }); await b.close(); })();
