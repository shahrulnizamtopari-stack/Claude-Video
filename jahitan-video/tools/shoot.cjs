// node tools/shoot.cjs <outdir> <width> t1 t2 …      stills
// node tools/shoot.cjs <outdir> <width> --range a b   frames a..b-1 at 30 fps
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const [out, w, ...r] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const range = r[0] === '--range', list = range ? Array.from({ length: r[2] - r[1] }, (_, i) => +r[1] + i) : r.map(Number);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('console', m => /error|warn/i.test(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 900))); p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto('file://' + path.resolve(__dirname, '../' + (process.env.PAGE || 'index.html')) + '?w=' + w); await p.waitForFunction('window.ready', null, { timeout: 180000 });
  for (const x of list) {
    const f = path.join(out, range ? `f${String(x).padStart(4, '0')}.jpg` : `t${x.toFixed(2)}.jpg`); if (range && fs.existsSync(f)) continue;
    const s = Date.now(); await p.evaluate(t => window.renderAt(t), range ? x / (+process.env.FPS || 30) : x);
    await p.screenshot({ path: f, type: 'jpeg', quality: 96, timeout: 180000 }); if (!range) console.log(f, Date.now() - s, 'ms');
  }
  await b.close();
})();
