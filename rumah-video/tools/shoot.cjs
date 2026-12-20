// node tools/shoot.cjs out_dir t1 t2 ...  -> out_dir/f-<t>.png  (serves rumah-video/ from disk)
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".woff2": "font/woff2", ".png": "image/png", ".jpg": "image/jpeg" };
(async () => {
  const [out, ...ts] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.route("http://local/**", (r) => { const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname));
    fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: MIME[path.extname(f)] || "application/octet-stream" }) : r.fulfill({ status: 404 }); });
  p.on("console", (m) => m.type() === "error" && console.log("console:", m.text()));
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.goto("http://local/index.html");
  await p.waitForSelector("body[data-ready]", { timeout: 120000 });
  if (process.env.HIDE) await p.addStyleTag({ content: `${process.env.HIDE}{visibility:hidden!important}` });
  for (const t of ts) {
    await p.evaluate((t) => window.__renderAt(+t), t);
    await p.screenshot({ path: `${out}/f-${t}.png` });
    console.log("shot", t);
  }
  await b.close();
})();
