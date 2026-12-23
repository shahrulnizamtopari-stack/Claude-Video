// node tools/stills.cjs <outDir> <scale> t1 t2 …  -> JPG stills (size 1080*scale), pages run in parallel
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), root = path.resolve(__dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => { const [out, sc, ...ts] = process.argv.slice(2), N = Math.min(3, ts.length); fs.mkdirSync(out, { recursive: true }); const st = Date.now();
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] });
  await Promise.all([...Array(N)].map(async (_, k) => { const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    p.on("pageerror", (e) => console.log("pageerror:", e.message, e.stack?.slice(0, 300))); p.on("console", (m) => m.type() === "error" && console.log("console:", m.text().slice(0, 600)));
    await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname)); if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "nf" }); r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }); });
    await p.goto(`http://local/index.html?scale=${sc}`); await p.waitForSelector("body[data-ready]", { timeout: 60000 });
    for (let i = k; i < ts.length; i += N) { const t0 = Date.now(); await p.evaluate((t) => window.__renderAt(t), +ts[i]); await p.screenshot({ path: `${out}/${String(i).padStart(2, "0")}_${ts[i]}.jpg`, type: "jpeg", quality: 88 }); if (i < N) console.log(ts[i], Date.now() - t0, "ms"); } }));
  await b.close(); console.log("done", ((Date.now() - st) / 1000).toFixed(1) + "s"); })().catch((e) => { console.error(e.message); process.exit(1); });
