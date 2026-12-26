#!/usr/bin/env node
// node render.mjs <project> check                 problems with framing, camera, captions, length
// node render.mjs <project> stills 0,3.5,8        stills + one contact sheet (add --size 540 to change width)
// node render.mjs <project> preview               540x960, 15 fps, captions burned in
// node render.mjs <project> final                 clean plate + captions layer + final 1080x1920 30 fps
// node render.mjs <project> captions              after editing captions: redo that layer and the final only
// node render.mjs <project> voice <name>          same picture with a second voice made by suara.py -> renders/final-<name>.mp4
// node render.mjs <project> serve                 live preview in a browser (click to play)
// Options: --from S --to S (part of the film, preview only)   --workers N
//          final --patch S-E: render only seconds S to E again and put them into the existing clean.mp4 (same length, same sound cues)
import http from 'node:http';
import { createRequire } from 'node:module';
import { renameSync, createReadStream, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';
import { cpus } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { mixAudio, loudness } from './sound.mjs';

const ENGINE = path.dirname(fileURLToPath(import.meta.url));
const [dir, mode = 'check', ...rest] = process.argv.slice(2);
if (!dir || !existsSync(path.join(dir, 'story.js'))) { console.error('usage: node render.mjs <project folder with story.js> check|stills|preview|final|captions|serve'); process.exit(1); }
const ROOT = path.resolve(dir), OUT = path.join(ROOT, 'renders'), VOICE = path.join(ROOT, 'assets', 'voiceover.mp3');
const opt = (name, fallback) => { const i = rest.indexOf(`--${name}`); return i < 0 ? fallback : Number(rest[i + 1]); };
mkdirSync(OUT, { recursive: true });

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const [base, rel] = url.startsWith('/dron/') ? [ENGINE, url.slice(6)] : url === '/' ? [ENGINE, 'index.html'] : [ROOT, url.slice(1)];
  const file = path.resolve(base, rel);
  if (!file.startsWith(base + path.sep) || !existsSync(file) || !statSync(file).isFile()) { res.writeHead(404).end(); return; }
  res.writeHead(200, { 'content-type': TYPES[path.extname(file)] ?? 'application/octet-stream', 'cache-control': 'no-store' });
  createReadStream(file).pipe(res);
});
await new Promise((ok) => server.listen(mode === 'serve' ? 8080 : 0, '127.0.0.1', ok));
const site = `http://127.0.0.1:${server.address().port}/`;
if (mode === 'serve') console.log('open', site);
else {
  const { chromium } = createRequire(import.meta.url)('playwright');
  const browsers = []; let broken = false;   // a shader that fails to compile draws nothing, so never deliver such a film
  const open = async (w) => {
    const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); browsers.push(b);
    const page = await b.newPage(); let failure = null;
    page.on('pageerror', (e) => { failure ??= e.stack || e.message || "error without a message (try node --check on the story files)"; });
    page.on('console', (m) => { if (m.type() !== 'error' || /404/.test(m.text())) return; console.error('[page]', m.text().slice(0, 1500)); broken ||= /Shader Error|WebGL/.test(m.text()); });
    await page.goto(`${site}?capture&w=${w}&h=${Math.round(w * 16 / 9)}${mode === 'voice' ? `&voice=${rest[0]}` : ''}`);
    for (let i = 0; !(await page.evaluate('!!window.DRON')); i++) {
      if (failure || i > 600) throw new Error(`story.js did not start: ${failure ?? 'timed out'}`);
      await new Promise((r) => setTimeout(r, 100));
    }
    return page;
  };
  const shoot = async (page, t, layer) => { const s = await page.evaluate(([a, b]) => window.DRON.frame(a, b), [t, layer]); if (broken) throw new Error('a shader failed to compile (see above)'); return Buffer.from(s.slice(s.indexOf(',') + 1), 'base64'); };
  const run = (args) => { const r = spawnSync('ffmpeg', ['-y', '-v', 'error', ...args], { stdio: ['ignore', 'inherit', 'inherit'] }); if (r.status) throw new Error('ffmpeg failed'); };
  // JPEG frames are full-range BT.601; phones expect limited-range BT.709
  const PHONE = ['-vf', 'scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv'];

  /** Render frames on several pages at once and feed them to ffmpeg in order. */
  async function encode(pages, { layer, fps, from, to, args, file, at = (t) => t }) {
    const total = Math.round((to - from) * fps), codec = layer === 'captions' ? 'png' : 'mjpeg', began = Date.now();
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', codec, '-i', '-', ...args, file], { stdio: ['pipe', 'inherit', 'inherit'] });
    const closed = new Promise((ok, bad) => ff.on('close', (c) => (c ? bad(new Error(`ffmpeg exit ${c}`)) : ok())));
    closed.catch(() => {}); ff.stdin.on('error', () => {});
    const ready = new Map(); let next = 0, written = 0, lastKey = null, lastPng = null;
    const flush = async () => { while (ready.has(written)) { const b = ready.get(written); ready.delete(written); written++; if (!ff.stdin.write(b)) await Promise.race([new Promise((r) => ff.stdin.once('drain', r)), closed]); if (written % (fps * 5) === 0) console.log(`  ${layer} ${written}/${total}  ${((Date.now() - began) / 1000).toFixed(0)}s`); } };
    let chain = Promise.resolve();
    await Promise.all(pages.map(async (page) => {
      while (next < total) {
        const f = next++, t = from + f / fps;
        if (layer === 'captions') { // one page: identical frames are reused
          const key = await page.evaluate((x) => window.DRON.captionKey(x), t);
          if (key !== lastKey) { lastPng = await shoot(page, t, layer); lastKey = key; }
          ready.set(f, lastPng);
        } else ready.set(f, await shoot(page, at(t), layer));
        await (chain = chain.then(flush));
      }
    }));
    ff.stdin.end(); await closed;
    console.log(`  ${layer}: ${total} frames in ${((Date.now() - began) / 1000).toFixed(0)}s`);
  }
  /** Smooth map from film time to old picture time through [new, old] points; after the last point the picture runs at normal speed again. */
  const warp = (pts) => {
    const n = pts.length, rate = pts.slice(1).map((p, i) => (p[1] - pts[i][1]) / (p[0] - pts[i][0])), m = pts.map((_, i) => (i === 0 ? rate[0] : i === n - 1 ? 1 : 2 * rate[i - 1] * rate[i] / (rate[i - 1] + rate[i])));
    return (t) => { if (t >= pts[n - 1][0]) return pts[n - 1][1] + t - pts[n - 1][0]; let i = 0; while (t > pts[i + 1][0]) i++; const [a, b] = [pts[i], pts[i + 1]], h = b[0] - a[0], k = (t - a[0]) / h, k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * a[1] + (k3 - 2 * k2 + k) * h * m[i] + (3 * k2 - 2 * k3) * b[1] + (k3 - k2) * h * m[i + 1]; };
  };
  const openAll = (w) => Promise.all(Array.from({ length: opt('workers', Math.max(1, Math.min(4, cpus().length - 1))) }, () => open(w)));
  const probe = (file) => spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration', '-of', 'compact=p=0:nk=1', file], { encoding: 'utf8' }).stdout.trim().replace(/\n/g, '  ');
  const report = async (page) => {
    const found = await page.evaluate('window.DRON.problems()'), { duration, captionCount } = await page.evaluate('({ duration: DRON.duration, captionCount: DRON.captionCount })');
    if (existsSync(VOICE)) {
      const v = +spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', VOICE], { encoding: 'utf8' }).stdout;
      if (duration < v) found.push(`film is ${duration}s but the voice is ${v.toFixed(2)}s: the end would be cut`);
    } else console.log('note: no assets/voiceover.mp3, so the film has effects only');
    if (!captionCount) console.log('note: no captions.json, so no captions');
    console.log(found.length ? `${found.length} problem(s):\n  - ${found.join('\n  - ')}` : `check passed (${duration}s, ${captionCount} caption phrases)`);
    return found.length;
  };
  const composite = (layerFile, name = '', sound = null, plate = `${OUT}/clean.mp4`) => {
    const file = `${OUT}/final${name}.mp4`;
    run(['-i', plate, '-i', layerFile, ...(sound ? ['-i', sound] : []), '-filter_complex', '[1]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[c];[0][c]overlay=eof_action=pass:format=yuv420,format=yuv420p', '-map', sound ? '2:a' : '0:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
      '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', ...(sound ? ['-c:a', 'aac', '-b:a', '192k'] : ['-c:a', 'copy']), '-movflags', '+faststart', file]);
    const l = loudness(file);
    console.log(`final: ${file}\n  ${probe(file)}\n  ${l.lufs} LUFS, peak ${l.peak} dB`);
  };
  const captionsLayer = async (name = '', length = 0) => {
    const page = await open(1080), duration = length || await page.evaluate('DRON.duration'), file = `${OUT}/captions${name}.mov`;
    await encode([page], { layer: 'captions', fps: 30, from: 0, to: duration, file, args: ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vf', 'scale=out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'] });
    return file;
  };

  try {
    if (mode === 'check') process.exitCode = (await report(await open(270))) ? 2 : 0;
    else if (mode === 'stills') {
      const times = (rest[0] ?? '').split(',').map(Number); if (!times.length || times.some(isNaN)) throw new Error('give times, e.g. stills 0,3.5,8');
      const page = await open(opt('size', 540)), files = [];
      for (const t of times) { const f = `${OUT}/still_${t.toFixed(2)}.jpg`; writeFileSync(f, await shoot(page, t, 'full')); files.push(f); }
      const cols = Math.min(6, files.length), rows = Math.ceil(files.length / cols);
      run([...files.flatMap((f) => ['-i', f]), '-filter_complex', files.map((_, i) => `[${i}]scale=300:-2[s${i}]`).join(';') + ';' + files.map((_, i) => `[s${i}]`).join('') + `concat=n=${files.length},tile=${cols}x${rows}:padding=6`, '-frames:v', '1', '-update', '1', `${OUT}/sheet.jpg`]);
      console.log(`${files.length} stills, sheet: ${OUT}/sheet.jpg`);
    } else if (mode === 'final' && rest.includes('--patch')) {
      const [a, b] = (rest[rest.indexOf('--patch') + 1] ?? '').split('-').map((x) => Math.round(+x * 30)), clean = `${OUT}/clean.mp4`, part = `${OUT}/patch.mp4`, next = `${OUT}/clean-new.mp4`;
      if (!(b > a) || !existsSync(clean)) throw new Error('use --patch 10.5-17.5, after a full final');
      const pages = await openAll(1080); if (await report(pages[0]) && !rest.includes('--force')) throw new Error('fix the problems above, or add --force if they are intended');
      await encode(pages, { layer: 'clean', fps: 30, from: a / 30, to: b / 30, file: part, args: [...PHONE, '-c:v', 'libx264', '-preset', 'medium', '-crf', '12'] });
      run(['-i', clean, '-i', part, '-filter_complex', `[0:v]split[x][y];[x]trim=end_frame=${a},setpts=N/30/TB[p];[1:v]setpts=N/30/TB[q];[y]trim=start_frame=${b},setpts=N/30/TB[r];[p][q][r]concat=n=3:v=1,format=yuv420p[v]`, '-map', '[v]', '-map', '0:a', '-r', '30', ...PHONE.slice(2), '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-c:a', 'copy', '-movflags', '+faststart', next]);
      renameSync(next, clean); composite(await captionsLayer());
    } else if (mode === 'preview' || mode === 'final') {
      const final = mode === 'final', pages = await openAll(final ? 1080 : 540);
      const bad = await report(pages[0]);
      if (bad && final && !rest.includes('--force')) throw new Error('fix the problems above, or add --force if they are intended');
      const duration = await pages[0].evaluate('DRON.duration'), from = final ? 0 : opt('from', 0), to = final ? duration : Math.min(duration, opt('to', duration));
      const audio = mixAudio({ voice: VOICE, cues: await pages[0].evaluate('DRON.sfx'), duration, dir: OUT });
      const file = `${OUT}/${final ? 'clean' : 'preview'}.mp4`;
      await encode(pages, { layer: final ? 'clean' : 'full', fps: final ? 30 : 15, from, to, file,
        args: ['-ss', String(from), '-t', String(to - from), '-i', audio.file, '-map', '0:v', '-map', '1:a', ...PHONE, '-c:v', 'libx264', '-preset', final ? 'medium' : 'veryfast', '-crf', final ? '14' : '22', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart'] });
      if (final) composite(await captionsLayer()); else console.log(`preview: ${file}\n  ${probe(file)}`);
    } else if (mode === 'captions') {
      if (!existsSync(`${OUT}/clean.mp4`)) throw new Error('no renders/clean.mp4 yet: run final first');
      composite(await captionsLayer());
    } else if (mode === 'voice') {
      const name = rest[0], voice = path.join(ROOT, 'assets', `voiceover-${name}.mp3`), dirV = path.join(OUT, `suara-${name}`);
      if (!/^[\w-]+$/.test(name ?? '') || !existsSync(voice) || !existsSync(path.join(ROOT, `captions-${name}.json`))) throw new Error('give the name of a voice made with suara.py');
      if (!existsSync(`${OUT}/clean.mp4`)) throw new Error('no renders/clean.mp4 yet: run final first');
      const page = await open(270), film = await page.evaluate('({ duration: DRON.duration, sfx: DRON.sfx })'), planFile = path.join(ROOT, `suara-${name}.json`), pts = existsSync(planFile) ? JSON.parse(readFileSync(planFile, 'utf8')).stretch : null; mkdirSync(dirV, { recursive: true });
      let { duration, sfx } = film, plate;
      if (pts) { // the picture runs slower up to pts.at(-1): render only that part, then go on with the clean plate
        const [end, old] = pts.at(-1), add = end - old, at = warp(pts), FADE = 0.5; if (Math.abs(add * 30 - Math.round(add * 30)) > 1e-6 || Math.abs(old * 30 - Math.round(old * 30)) > 1e-6) throw new Error('stretch must end on a whole frame (1/30 s)');
        const when = (t) => { if (t >= old) return t + add; let a = 0, b = end; for (let i = 0; i < 40; i++) { const c = (a + b) / 2; if (at(c) < t) a = c; else b = c; } return a; };
        duration = +(duration + add).toFixed(3); sfx = sfx.map((s) => ({ ...s, ...(s.at === undefined ? {} : { at: when(s.at) }), ...(s.from === undefined ? {} : { from: when(s.from), to: when(s.to) }) }));
        const part = `${dirV}/part.mp4`; plate = `${dirV}/plate.mp4`;
        if (!rest.includes('--keep') || !existsSync(part)) await encode(await openAll(1080), { layer: 'clean', fps: 30, from: 0, to: end + FADE, at, file: part, args: [...PHONE, '-c:v', 'libx264', '-preset', 'medium', '-crf', '12'] });
        run(['-i', part, '-i', `${OUT}/clean.mp4`, '-filter_complex', `[0:v]settb=1/30,setpts=N[a];[1:v]trim=start_frame=${Math.round(old * 30)},settb=1/30,setpts=N[b];[a][b]xfade=transition=fade:duration=${FADE}:offset=${end},format=yuv420p`, '-r', '30', '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', plate]);
      }
      const length = +probe(voice).split('|').at(-1).trim().split(/\s+/).at(-1); if (length > duration + 0.05) throw new Error(`the voice is ${length}s but the film is ${duration}s`);
      composite(await captionsLayer(`-${name}`, duration), `-${name}`, mixAudio({ voice, cues: sfx, duration, dir: dirV }).file, plate);
    } else throw new Error(`unknown mode ${mode}`);
  } catch (e) { console.error(String(e.message ?? e)); process.exitCode = 1; }
  await Promise.all(browsers.map((b) => b.close())); server.close();
}
