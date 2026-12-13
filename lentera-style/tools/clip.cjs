// NODE_PATH=$(npm root -g) node tools/clip.cjs <out.mp4> <seconds> [fps] [dsf]  -> silent preview clip straight from index.html
const { chromium } = require("playwright"); const { spawn } = require("child_process");
const http = require("http"), fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, ".."); const [out, secs, fps = 30, dsf = 0.5] = process.argv.slice(2);
const TYPES = { ".js": "text/javascript", ".html": "text/html", ".woff2": "font/woff2" };
const srv = http.createServer((req, res) => { const f = path.join(root, decodeURIComponent(req.url.split("?")[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res);
}).listen(0, async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: +dsf });
  await p.goto(`http://localhost:${srv.address().port}/index.html`); await p.waitForFunction(() => window.__renderAt, null, { timeout: 60000 });
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", out], { stdio: ["pipe", "inherit", "inherit"] });
  const n = Math.round(+secs * +fps);
  for (let i = 0; i < n; i++) { await p.evaluate((t) => window.__renderAt(t), i / +fps); ff.stdin.write(await p.screenshot({ type: "jpeg", quality: 92 })); }
  ff.stdin.end(); ff.on("close", async () => { await b.close(); srv.close(); });
});
