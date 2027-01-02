// node tools/preview.cjs out part parts -> every frame at 540x960 (jpg)
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), ROOT = path.resolve(__dirname, "..");
const M = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => { const [out, a, n] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 540, height: 960 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message)); await p.addInitScript(() => { window.__hyperframes = { getVariables: () => ({ previewScale: 0.5 }) }; });
  await p.route("http://local/**", (r) => { const f = path.join(ROOT, new URL(r.request().url()).pathname); fs.existsSync(f) ? r.fulfill({ contentType: M[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: "" }); });
  await p.goto("http://local/index.html"); await p.waitForFunction(() => window.__renderAt, null, { timeout: 60000 }); await p.addStyleTag({ content: "#root{zoom:.5}" });
  const N = Math.floor(30 * +(await p.evaluate(() => document.getElementById("root").dataset.duration)));
  const s = Math.floor(N * a / n), e = Math.floor(N * (+a + 1) / n); for (let i = s; i < e; i++) { await p.evaluate((t) => window.__renderAt(t), i / 30); await p.screenshot({ path: `${out}/${String(i).padStart(4, "0")}.jpg`, type: "jpeg", quality: 92 }); } await b.close(); })();
