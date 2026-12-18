// node tools/snap_cover_bg.cjs t -> boards/cover-bg.jpg (film frame at t, no captions/cards). Server on :8765.
const { chromium } = require("playwright");
(async () => { const t = +(process.argv[2] || 40.8); const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("http://localhost:8765/index.html"); await p.waitForFunction(() => window.__renderAt, null, { timeout: 90000 });
  await p.addStyleTag({ content: "#cap,#cards,.anggaran{visibility:hidden!important}" });
  await p.evaluate((t) => window.__renderAt(t), t); await p.waitForTimeout(100);
  await p.screenshot({ path: "boards/cover-bg.jpg", type: "jpeg", quality: 94 }); await b.close(); })();
