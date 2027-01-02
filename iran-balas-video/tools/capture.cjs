// node tools/capture.cjs outdir part parts [max] -> full 1080x1920 frames (jpeg q97), skips frames already there, so it can resume
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), ROOT = path.resolve(__dirname, "..");
const M = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
(async () => { const [out, a, n, max] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.route("http://local/**", (r) => { const f = path.join(ROOT, new URL(r.request().url()).pathname); fs.existsSync(f) ? r.fulfill({ contentType: M[path.extname(f)] || "application/octet-stream", body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: "" }); });
  await p.goto("http://local/index.html"); await p.waitForFunction(() => window.__renderAt, null, { timeout: 60000 });
  const cdp = await p.context().newCDPSession(p), N = Math.round(30 * +(await p.evaluate(() => document.getElementById("root").dataset.duration))); let k = 0;
  for (let i = +a; i < N; i += +n) { const f = `${out}/${String(i).padStart(4, "0")}.jpg`; if (fs.existsSync(f)) continue;
    await p.evaluate((t) => window.__renderAt(t), i / 30); const { data } = await cdp.send("Page.captureScreenshot", { format: "jpeg", quality: 97 }); fs.writeFileSync(f + ".tmp", Buffer.from(data, "base64")); fs.renameSync(f + ".tmp", f); if (max && ++k >= +max) break; }
  await b.close(); })();
