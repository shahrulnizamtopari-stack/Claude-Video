// node tools/verify.cjs plate.mp4 plate [step=0.2] [workers=4] -> compares the rendered layer with frames drawn alone, out of order, on a page that is reset between frames.
// Finds faults that single stills cannot show (stale tiles, state left over from the shot before). Prints every time where many pixels differ.
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), os = require("os"), { execFileSync } = require("child_process");
const root = path.resolve(__dirname, ".."), [vid, layer = "plate", step = 0.2, W = 4] = process.argv.slice(2), DUR = +fs.readFileSync(path.join(root, "assets/story.js"), "utf8").match(/DUR: ([\d.]+)/)[1], FPS = 30;
const types = { ".html": "text/html", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2" };
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "verify-")), k = Math.round(step * FPS), n = Math.floor(DUR * FPS / k);
const order = [...Array(n).keys()].sort((a, b) => (a * 7919) % n - (b * 7919) % n);
(async () => {
  await Promise.all([...Array(+W)].map(async (_, w) => { const br = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
    await p.route("http://local/**", (r) => { const f = path.join(root, decodeURIComponent(new URL(r.request().url()).pathname)); r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { "content-type": types[path.extname(f)] || "application/octet-stream" } }); });
    p.setDefaultTimeout(120000); await p.goto("http://local/index.html?layer=" + layer); await p.waitForSelector("body[data-ready]"); await p.waitForLoadState("networkidle");
    if (layer === "caps") await p.addStyleTag({ content: "html,body{background:#000!important}" });
    for (let j = w; j < n; j += +W) { const i = order[j]; await p.evaluate((t) => { const r = document.getElementById("root"); r.style.display = "none"; r.offsetHeight; window.__renderAt(t); r.style.display = ""; }, i * k / FPS);
      fs.writeFileSync(path.join(dir, String(i).padStart(4, "0") + ".jpg"), await p.screenshot({ type: "jpeg", quality: 97 })); }
    await br.close(); }));
  console.log(execFileSync("python3", ["-c", `
import sys,subprocess,io,numpy as np
from PIL import Image
v,d,k,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); w,h=540,960
p=subprocess.Popen(["ffmpeg","-v","error","-i",v,"-vf",f"select=not(mod(n\\\\,{k})),"+("format=gbrap,premultiply=inplace=1," if v.endswith(".mov") else "")+f"scale={w}:{h}:flags=area","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
bad=0;worst=0
for i in range(n):
    a=np.frombuffer(p.stdout.read(w*h),np.uint8).reshape(h,w).astype(int); b=np.array(Image.open(f"{d}/{i:04d}.jpg").convert("L").resize((w,h),Image.BOX)).astype(int)
    c=int((abs(a-b)>14).sum()); worst=max(worst,c)
    if c>150: bad+=1; print("differs at %.2f s: %d px"%(i*k/30,c))
print(n,"frames compared,",bad,"bad, worst",worst,"px")
`, vid, dir, String(k), String(n)]).toString()); fs.rmSync(dir, { recursive: true }); })();
