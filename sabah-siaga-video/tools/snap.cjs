// node tools/snap.cjs <outdir> t1 t2 ... -> full-size stills (files served via page.route). SCALE=0.5 for a faster 3D pass.
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, ".."), MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => { const [out, ...ts] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.addInitScript((s) => { window.__hyperframes = { getVariables: () => ({ previewScale: s }) }; }, +(process.env.SCALE || 1));
  await p.route("http://local/**", (r) => { const f = path.join(ROOT, decodeURIComponent(new URL(r.request().url()).pathname)); if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "" });
    r.fulfill({ status: 200, contentType: MIME[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) }); });
  await p.goto("http://local/index.html"); await p.waitForSelector("body[data-ready]", { timeout: 90000 });
  for (const t of ts) { await p.evaluate((t) => window.__renderAt(t), +t); await p.screenshot({ path: path.join(out, `t${(+t).toFixed(2).padStart(5, "0")}.${process.env.JPG ? "jpg" : "png"}`), ...(process.env.JPG ? { type: "jpeg", quality: 85 } : {}) }); }
  await b.close(); })();
