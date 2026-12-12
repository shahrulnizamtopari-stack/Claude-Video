// PREVIEW=1 -> 540x960. node tools/final.cjs out.mp4 [t0] [t1] [fps]  -> 1080x1920 silent clean video rendered frame by frame (no server needed)
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), { spawn } = require("child_process");
const root = path.resolve(__dirname, "..");
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".css": "text/css", ".mp4": "video/mp4" };
(async () => {
  const [out, t0 = 0, t1 = 65, fps = 30] = process.argv.slice(2);
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist"] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: process.env.PREVIEW ? 0.5 : 1 });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname));
    if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: "nf" });
    r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }); });
  await p.goto("http://local/index.html" + (process.env.PREVIEW ? "?scale=0.5" : ""));
  await p.waitForSelector("body[data-ready]", { timeout: 120000 }); await p.evaluate(() => document.fonts.ready);
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium", out], { stdio: ["pipe", "inherit", "inherit"] });
  const n = Math.round((t1 - t0) * fps), st = Date.now();
  for (let i = 0; i < n; i++) {
    const t = +t0 + i / fps; await p.evaluate((t) => window.__renderAt(t), t);
    const buf = await p.screenshot({ type: "jpeg", quality: 95 }); if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    if (i % 150 === 0) console.log(`frame ${i}/${n} ${((Date.now() - st) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); await b.close(); console.log("done", out, ((Date.now() - st) / 1000).toFixed(0) + "s");
})();
