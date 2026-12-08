// node tools/shoot_frames.cjs [frames...] -> boards/frame-0N.png  (serves files from disk, no server needed)
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".jpg": "image/jpeg", ".png": "image/png", ".woff2": "font/woff2", ".css": "text/css", ".mp4": "video/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav" };
async function serve(p) {
  await p.route("http://local.test/**", (r) => {
    const u = new URL(r.request().url()); const f = path.join(ROOT, decodeURIComponent(u.pathname));
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) return r.fulfill({ status: 404, body: "nf" });
    r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": MIME[path.extname(f)] || "application/octet-stream" } });
  });
}
(async () => {
  const fr = process.argv.slice(2).length ? process.argv.slice(2) : ["1", "2", "3", "4", "5", "6", "7", "8", "9"];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await serve(p);
  p.on("console", (m) => m.type() === "error" && console.log("console:", m.text()));
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  for (const f of fr) {
    await p.goto(`http://local.test/boards/frame.html?f=${f}`);
    await p.waitForSelector("body[data-ready]", { timeout: 90000 });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(ROOT, `boards/frame-0${f}.png`) });
    console.log("shot", f);
  }
  await b.close();
})();
