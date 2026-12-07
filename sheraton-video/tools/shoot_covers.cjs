const { chromium } = require("playwright"); const path = require("path"); const R = "/home/user/Claude-Video/sheraton-video";
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const n of ["A", "B"]) { await p.goto("file://" + R + `/boards/cover${n}.html`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: R + `/cover-${n}.jpg`, type: "jpeg", quality: 92 }); } await b.close(); })();
