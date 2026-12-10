// node tools/shoot_frames_r.cjs [frames...]  -> boards/frame-0N.png
// No local server needed: Playwright serves the project files from disk via page.route.
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".woff2": "font/woff2",
  ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".css": "text/css" };
(async () => {
  const fr = process.argv.slice(2).length ? process.argv.slice(2) : ["1", "2", "3", "4", "5", "6", "7", "8", "9"];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.route("http://proj.local/**", (r) => {
    const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) return r.fulfill({ status: 404, body: "" });
    r.fulfill({ status: 200, body: fs.readFileSync(f), contentType: TYPES[path.extname(f)] || "application/octet-stream" });
  });
  p.on("console", (m) => m.type() === "error" && console.log("console:", m.text()));
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  for (const f of fr) {
    await p.goto(`http://proj.local/boards/frame.html?f=${f}`);
    await p.waitForSelector("body[data-ready]", { timeout: 90000 });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(ROOT, `boards/frame-0${f}.png`) });
    console.log("shot", f);
  }
  await b.close();
})();
