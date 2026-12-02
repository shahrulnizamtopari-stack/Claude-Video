// node tools/shoot_frames.cjs [frames...] -> boards/frame-0N.png (file://)
const { chromium } = require("playwright"); const path = require("path");
(async () => {
  const fr = process.argv.slice(2).length ? process.argv.slice(2) : ["1","2","3","4","5","6","7","8","9","10"];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  for (const f of fr) { await p.goto("file://" + path.resolve(__dirname, "../boards/frame.html") + "?f=" + f);
    await p.waitForSelector("body[data-ready]", { timeout: 30000 }); await p.screenshot({ path: path.resolve(__dirname, `../boards/frame-${String(f).padStart(2,"0")}.png`) }); }
  await b.close();
})();
