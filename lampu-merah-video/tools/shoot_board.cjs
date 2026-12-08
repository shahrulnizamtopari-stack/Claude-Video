const { chromium } = require("playwright"); const path = require("path");
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1800, height: 1000 }, deviceScaleFactor: 2 });
  await p.goto("file://" + path.resolve(__dirname, "../boards/storyboard.html")); await p.waitForTimeout(1500);
  await p.screenshot({ path: path.resolve(__dirname, "../boards/storyboard.png"), fullPage: true }); await b.close(); })();
