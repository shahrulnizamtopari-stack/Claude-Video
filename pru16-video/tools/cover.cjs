// node tools/cover.cjs [out.jpg] [t]: 1080x1920 cover = a clean 3D frame of the film + its own title.
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), root = path.resolve(__dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => { const [out = "cover.jpg", t = "2.15"] = process.argv.slice(2), b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname)); if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "nf" }); r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }); });
  await p.goto("http://local/index.html?layer=plate"); await p.waitForSelector("body[data-ready]", { timeout: 90000 });
  await p.evaluate((t) => { window.__renderAt(t); document.getElementById("ov").style.display = "none"; document.getElementById("ui").insertAdjacentHTML("beforeend", `
    <div class="c" style="top:${+t > 2.6 ? 236 : 400}px"><span class="pill pw" style="font-size:40px">HARGA UNTUK MENGUNDI</span></div>
    <div class="c h1" style="top:1200px;font-size:166px;letter-spacing:-7px">BUBAR<br><em class="r">SEKARANG?</em></div>`); }, +t);
  await p.screenshot({ path: path.join(root, out), type: "jpeg", quality: 94 }); await b.close(); console.log("ok"); })();
