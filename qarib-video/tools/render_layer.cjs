// Final render of one layer, a frame range at a time (run several in parallel, then concat).
// NODE_PATH=$(npm root -g) node tools/render_layer.cjs <clean|caps> <out> <fromFrame> <toFrame> [fps]
//   clean -> H.264 (no captions, CRF 16)   caps -> ProRes 4444 .mov with alpha (captions only)
const { chromium } = require("playwright"); const { spawn } = require("child_process");
const http = require("http"), fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, ".."); const [layer, out, from, to, fps = 30] = process.argv.slice(2);
const TYPES = { ".js": "text/javascript", ".html": "text/html", ".woff2": "font/woff2" };
const srv = http.createServer((req, res) => { const f = path.join(root, decodeURIComponent(req.url.split("?")[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res);
}).listen(0, async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on("pageerror", (e) => console.error("pageerror", e.message));
  await p.goto(`http://localhost:${srv.address().port}/index.html?layer=${layer}`); await p.waitForFunction(() => window.__renderAt, null, { timeout: 60000 });
  const caps = layer === "caps";
  const enc = caps ? ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"] : ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p"];
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-i", "-", ...enc, out], { stdio: ["pipe", "inherit", "inherit"] });
  const t0 = Date.now();
  for (let i = +from; i < +to; i++) {
    await p.evaluate((t) => window.__renderAt(t), i / +fps);
    const img = caps ? await p.screenshot({ type: "png", omitBackground: true }) : await p.screenshot({ type: "jpeg", quality: 95 });
    if (!ff.stdin.write(img)) await new Promise((r) => ff.stdin.once("drain", r));
    if ((i - +from) % 150 === 0) console.log(`${layer} ${from}-${to}: frame ${i} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end(); ff.on("close", async () => { console.log(`${layer} ${from}-${to}: done`); await b.close(); srv.close(); });
});
