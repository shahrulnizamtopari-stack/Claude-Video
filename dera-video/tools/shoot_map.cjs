// node tools/shoot_map.cjs [frames...] -> boards/map-0N.png  (needs: python3 -m http.server 8766 in dera-video/)
const { chromium } = require("playwright");
(async () => {
  const fr = process.argv.slice(2).length ? process.argv.slice(2) : ["1", "2"];
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on("console", (m) => m.type() === "error" && console.log("console:", m.text()));
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  for (const f of fr) {
    await p.goto(`http://localhost:8766/boards/map.html?f=${f}`);
    await p.waitForSelector("body[data-ready]", { timeout: 90000 });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `boards/map-0${f}.png` });
    console.log("shot", f);
  }
  await b.close();
})();
