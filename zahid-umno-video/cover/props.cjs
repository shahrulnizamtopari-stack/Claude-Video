// node props.cjs -> latar.jpg (assembly hall) and tali.png (the frayed rope, transparent), both from ../assets/room.js
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), root = path.resolve(__dirname, "..");
const T = { ".js": "text/javascript", ".woff2": "font/woff2" };
(async () => { const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  for (const [set, t, out, clear] of [["suara", 20.1, "latar.jpg", 0], ["tali", 40.4, "tali.png", 1]]) { const p = await b.newPage(); p.on("pageerror", (e) => console.log(e.message));
    await p.route("http://local/**", (r) => { const u = new URL(r.request().url()).pathname; if (u == "/") return r.fulfill({ contentType: "text/html", body: `<style>@font-face{font-family:Mont;font-weight:700;src:url(assets/fonts/montserrat-latin-700-normal.woff2)}@font-face{font-family:Barlow;font-weight:700;src:url(assets/fonts/barlow-condensed-latin-700-normal.woff2)}</style><canvas id=c width=1080 height=1420></canvas><script src="assets/story.js"></script><script type=module src="assets/room.js"></script>` });
      let d = fs.readFileSync(path.join(root, u)); if (clear && u.endsWith("room.js")) { d = d.toString(); for (const [a, z] of [["antialias:true,", "antialias:true,alpha:true,"], ['scene.background=C3("#04090f");', ""], ["boxG.material.opacity=.2+.25*b;", ""], ["x.globalAlpha=.42;", "x.globalAlpha=0;"]]) { if (!d.includes(a)) throw a; d = d.replace(a, z); } }
      r.fulfill({ contentType: T[path.extname(u)], body: d }); });
    await p.goto("http://local/"); await p.waitForFunction(() => window.ROOM, null, { timeout: 60000 }); await p.evaluate(() => ROOM.ready);
    const s = await p.evaluate(([n, t, m]) => { const c = document.getElementById("c"); ROOM.draw(n, t, c); return c.toDataURL(m, .92); }, [set, t, clear ? "image/png" : "image/jpeg"]); fs.writeFileSync(path.join(__dirname, out), Buffer.from(s.split(",")[1], "base64")); await p.close(); }
  await b.close(); })();
