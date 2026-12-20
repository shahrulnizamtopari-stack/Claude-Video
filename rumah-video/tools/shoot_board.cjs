const { chromium } = require("playwright"); const path = require("path");
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2000, height: 1200 } });
  await p.goto("file://" + path.resolve(__dirname, "../boards/storyboard.html")); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.resolve(__dirname, "../boards/storyboard.png"), fullPage: true }); await b.close(); })();
