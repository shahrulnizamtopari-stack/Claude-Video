// node tools/shoot_frames.cjs [frames...] -> boards/frame-0N.png (needs python3 -m http.server 8766 in jalankaki-video/)
const { chromium } = require("playwright"); const path = require("path");
(async () => {
  const fr = process.argv.slice(2).length ? process.argv.slice(2) : ["1","2","3","4","5","6","7","8","9"];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  for (const f of fr) { await p.goto("http://localhost:8766/boards/frame.html?f=" + f);
    await p.waitForSelector("body[data-ready]", { timeout: 90000 }); await p.screenshot({ path: path.resolve(__dirname, `../boards/frame-0${f}.png`) }); }
  await b.close();
})();
