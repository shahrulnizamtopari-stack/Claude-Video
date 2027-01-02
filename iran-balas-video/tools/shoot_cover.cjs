// node tools/snap.cjs outdir scale t1 t2 ... -> stills of index.html (files served from disk)
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), ROOT = path.resolve(__dirname, "..");
const M = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => { const [out, sc, ...ts] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.addInitScript((s) => { window.__hyperframes = { getVariables: () => ({ previewScale: s }) }; }, +sc);
  await p.route("http://local/**", (r) => { const f = path.join(ROOT, new URL(r.request().url()).pathname); fs.existsSync(f) ? r.fulfill({ contentType: M[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: "" }); });
  await p.goto("http://local/index.html"); await p.waitForFunction(() => window.__renderAt, null, { timeout: 60000 });
  for (const t of ts) { await p.evaluate((t) => window.__renderAt(+t), t);await p.addStyleTag({content:"#cap,#tint .x{display:none!important}"}); await p.screenshot({ path: `${out}/${(+t).toFixed(2).padStart(5, "0")}.jpg`, type: "jpeg", quality: 90 }); } await b.close(); })();
