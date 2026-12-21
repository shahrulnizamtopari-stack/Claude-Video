// node tools/cover_bg.cjs out.png t  -> clean map still (no UI) at time t (server on :8765)
const { chromium } = require("playwright");
(async () => {
  const [out, t] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto("http://localhost:8765/index.html");
  await p.waitForFunction(() => window.__renderAt, null, { timeout: 90000 });
  await p.evaluate((t) => window.__renderAt(+t), t);
  await p.addStyleTag({ content: "#cap,#cards,#bar,#hook,#final,#outro,#tint,.tag{visibility:hidden!important}" });
  await p.waitForTimeout(100);
  await p.screenshot({ path: out });
  await b.close();
})();
