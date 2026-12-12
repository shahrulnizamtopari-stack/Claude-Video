// node shoot.cjs -> poster.jpg (1080x1350) from poster.html
const { chromium } = require("playwright"); const path = require("path");
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto("file://" + path.resolve(__dirname, "poster.html")); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.screenshot({ path: path.resolve(__dirname, "poster.jpg"), type: "jpeg", quality: 92 }); await b.close(); })();
