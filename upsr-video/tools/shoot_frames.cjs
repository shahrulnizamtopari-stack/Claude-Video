const { chromium } = require("playwright");
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1800, height: 1000 }, deviceScaleFactor: 2 });
  await p.goto("http://localhost:8765/boards/storyboard.html"); await p.waitForTimeout(1500);
  await p.screenshot({ path: "boards/storyboard.png", fullPage: true });
  const fs = await p.$$(".f"); for (let i = 0; i < fs.length; i++) await fs[i].screenshot({ path: `boards/frame-${String(i + 1).padStart(2, "0")}.png` });
  await b.close(); })();
