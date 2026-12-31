// node tools/final.cjs out layer [workers] [fps] [scale] [from s] [to s] -> every frame of index.html. layer: plate (x264 mp4) | caps (qtrle mov with alpha) | all
// Several browsers render separate time slices at once; the slices are joined without re-encoding.
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), { spawn, execFileSync } = require("child_process");
const root = path.resolve(__dirname, ".."), DUR = +fs.readFileSync(path.join(root, "assets/story.js"), "utf8").match(/DUR: ([\d.]+)/)[1];
const types = { ".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
const [out, layer = "all", workers = 3, fps = 30, scale = 1, from = 0, to = DUR] = process.argv.slice(2), F0 = Math.round(from * fps), N = Math.round(to * fps) - F0, caps = layer === "caps", ext = caps ? "mov" : "mp4";
async function slice(w, a, b, part) {
  const br = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await br.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: +scale });  p.setDefaultTimeout(180000);
  p.on("pageerror", (e) => { console.log("pageerror:", e.message); process.exitCode = 1; });
  await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname)); if (!fs.existsSync(f)) { console.log("missing", f); return r.fulfill({ status: 404, body: "" }); } r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }); });
  await p.goto("http://local/index.html" + (layer === "all" ? "" : "?layer=" + layer)); await p.waitForSelector("body[data-ready]"); await p.waitForLoadState("networkidle");
  // decode every picture first so no slice starts on a blank photo
  await p.evaluate(async () => { const u = new Set([...document.querySelectorAll("*")].flatMap((e) => [...getComputedStyle(e).backgroundImage.matchAll(/url\("(.*?)"\)/g)].map((m) => m[1]))); await Promise.all([...u].map((s) => { const i = new Image(); i.src = s; return i.decode(); })); });
  const enc = caps ? ["-c:v", "qtrle", "-pix_fmt", "argb"] : ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-preset", "fast"];
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-i", "-", "-threads", "2", ...enc, part], { stdio: ["pipe", "inherit", "inherit"] });
  for (let i = a; i < b; i++) { 
    // full repaint every frame: after a clip-path wipe Chromium keeps stale tiles (missing scrim in blocks), only at full size and only in sequence
    await p.evaluate((t) => { window.__renderAt(t); const r = document.getElementById("root"); r.style.display = "none"; r.offsetHeight; r.style.display = ""; }, i / fps);
    const buf = await p.screenshot(caps ? { type: "png", omitBackground: true } : { type: "jpeg", quality: 97 }); if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); await br.close();
}
(async () => { const st = Date.now(), W = +workers, parts = [...Array(W)].map((_, w) => path.resolve(`${out}.part${w}.${ext}`));
  await Promise.all(parts.map((p, w) => slice(w, F0 + Math.round(N * w / W), F0 + Math.round(N * (w + 1) / W), p)));
  const l = path.resolve(out + ".txt"); fs.writeFileSync(l, parts.map((p) => `file '${p}'`).join("\n")); execFileSync("ffmpeg", ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", l, "-c", "copy", out]); [...parts, l].forEach((f) => fs.unlinkSync(f)); console.log("done", out, N, "frames", ((Date.now() - st) / 1000).toFixed(0) + "s"); })();
