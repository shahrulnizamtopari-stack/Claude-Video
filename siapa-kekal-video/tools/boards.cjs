// node tools/boards.cjs [f1 f2 ...]  Shoots the storyboard frames (3 at a time), then boards/storyboard.jpg.
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => {
  const only = process.env.ONLY; const todo = process.argv.length > 2 ? process.argv.slice(2).map(Number) : [...Array(23)].map((_, i) => i + 1);
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] });
  const shoot = async (url, out, w, h, full) => {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    p.on("pageerror", (e) => console.log("ERR", url, e.message));
    await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname));
      fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }) : (console.log("404", f), r.fulfill({ status: 404, body: "" })); });
    try { await p.goto("http://local/" + url); await p.waitForSelector("body[data-ready]", { timeout: 60000 }); await p.evaluate(() => document.fonts.ready);
      await p.screenshot({ path: path.join(root, out), type: "jpeg", quality: 88, fullPage: full }); } catch (e) { console.log("FAIL", url, e.message.split("\n")[0]); }
    await p.close();
  };
  await Promise.all([0, 1, 2].map(async () => { while (todo.length) { const f = todo.shift(); await shoot(`boards/frame.html?f=${f}`, `boards/frame-${String(f).padStart(2, "0")}.jpg`, 1080, 1920); } }));
  await shoot("boards/storyboard.html", "boards/storyboard.jpg", 1900, 1000, true); await b.close();
})();
