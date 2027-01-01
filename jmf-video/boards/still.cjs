const { chromium } = require('playwright'); const path = require('path');
(async () => { const [src, out] = process.argv.slice(2); const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(src)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.screenshot({ path: out, type: 'jpeg', quality: 92 }); await b.close(); })();
