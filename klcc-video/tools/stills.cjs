// node tools/stills.cjs outdir [shot[@p] ...]  -> 540x960 stills (FULL=1: 1080x1920). Shots are 1-based; no args = all.
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"); const root = path.resolve(__dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".woff2": "font/woff2" };
(async () => { const [out, ...a] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: process.env.FULL ? 1 : 0.5 });
  p.on("pageerror", (e) => console.log("pageerror:", e.message)); p.on("console", (m) => m.type() === "error" && console.log(m.text().slice(0, 900)));
  await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname)); if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "" }); r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }); });
  await p.goto("http://local/index.html?scale=" + (process.env.FULL ? 1 : 0.5)); await p.waitForSelector("body[data-ready]", { timeout: 60000 });
  const n = await p.evaluate(() => window.SHOTS.length); const list = a.length ? a : Array.from({ length: n }, (_, i) => String(i + 1));
  for (const s of list) { const [i, q] = s.split("@"); const ms = await p.evaluate(([i, q]) => window.__shot(i - 1, q), [+i, q === undefined ? undefined : +q]); await p.screenshot({ path: path.join(out, `shot-${String(i).padStart(2, "0")}${q ? "-" + q : ""}.jpg`), type: "jpeg", quality: 88 }); console.log(i, ms + "ms"); }
  await b.close(); })();
