// NODE_PATH=$(npm root -g) node tools/shoot_bg.cjs <outDir> t1 t2 ... -> full-size 1080x1920 film frames with no captions/labels/UI (cover backgrounds)
const { chromium } = require("playwright");
const http = require("http"), fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "..");
const [out, ...times] = process.argv.slice(2);
const TYPES = { ".js": "text/javascript", ".html": "text/html", ".woff2": "font/woff2" };
const srv = http.createServer((req, res) => {
  const f = path.join(root, decodeURIComponent(req.url.split("?")[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res);
}).listen(0, async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto(`http://localhost:${srv.address().port}/index.html`);
  await p.waitForFunction(() => window.__renderAt, null, { timeout: 120000 });
  await p.addStyleTag({ content: "#caps,#labels,#lines,#pill,#meter,#tips,#rw,#rwv{display:none!important}" });
  fs.mkdirSync(out, { recursive: true });
  for (const t of times) { await p.evaluate((t) => window.__renderAt(t), +t); await p.screenshot({ path: path.join(out, `bg${(+t).toFixed(2)}.png`) }); }
  await b.close(); srv.close();
});
