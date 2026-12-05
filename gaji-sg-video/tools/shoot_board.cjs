// node tools/shoot_board.cjs  -> boards/storyboard.png [dpr] [file.html]
const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1350, height: 1000 }, deviceScaleFactor: Number(process.argv[2] || 2) });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  p.on("console", (m) => m.type() === "error" && console.log("console:", m.text()));
  await p.goto("file://" + require("path").resolve(__dirname, "../boards/" + (process.argv[3] || "storyboard.html")));
  await p.waitForSelector("body[data-ready]");
  await p.screenshot({ path: "boards/storyboard.png", fullPage: true });
  await b.close();
})();
