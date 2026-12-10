// node tools/shoot_props.cjs outdir -> PNG frames of each prop test (server on :8765)
const { chromium } = require("playwright");
(async () => { const out = process.argv[2]; const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on("pageerror", (e) => console.log("pageerror:", e.message));
  await p.goto("http://localhost:8765/boards/props-test.html"); await p.waitForSelector("body[data-ready]");
  let n = 0; for (const [k, d] of [["burst", 3], ["stack", 3], ["cane", 3], ["gavel", 2.4], ["mules", 2.6]]) for (let t = 0; t < d; t += 1 / 30) {
    await p.evaluate(([k, t]) => window.__r(k, t), [k, t]); await p.screenshot({ path: `${out}/f${String(n++).padStart(4, "0")}.jpg`, type: "jpeg", quality: 80 }); }
  console.log("frames", n); await b.close(); })();
