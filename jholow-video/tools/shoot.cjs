// node tools/shoot.cjs <page relative to project> <out.png> [w h] [transparent]
// Serves the project folder from disk through page.route (no local server needed).
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".css": "text/css", ".mp4": "video/mp4" };
(async () => {
  const [pg, out, w = 1080, h = 1920, transp] = process.argv.slice(2);
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  p.on("console", (m) => m.type() === "error" && console.log("console:", m.text()));
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.route("http://local/**", (r) => {
    const u = new URL(r.request().url()); const f = path.join(root, decodeURIComponent(u.pathname));
    if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "nf" });
    r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } });
  });
  await p.goto("http://local/" + pg);
  await p.waitForSelector("body[data-ready]", { timeout: 120000 });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: out, omitBackground: !!transp, fullPage: true });
  await b.close(); console.log("shot", out);
})();
