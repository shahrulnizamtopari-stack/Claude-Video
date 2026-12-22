// node tools/shoot_char.cjs <outdir> <width> pose[-framing] …
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => { const [out, w, ...r] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('console', m => /error/.test(m.type()) && console.log(m.text().slice(0, 700))); p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto('file://' + path.resolve(__dirname, '../char.html') + '?w=' + w); await p.waitForFunction('window.ready', null, { timeout: 60000 });
  for (const x of r) { const s = Date.now(); await p.evaluate(n => window.renderAt(n), x); await p.screenshot({ path: path.join(out, x + '.jpg'), type: 'jpeg', quality: 95 }); console.log(x, Date.now() - s, 'ms'); } await b.close(); })();
