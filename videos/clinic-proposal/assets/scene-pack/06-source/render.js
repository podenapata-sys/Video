// node render.js <dir> <out.mp4> [fps]  — seeks the GSAP timeline frame by frame and pipes JPEGs to ffmpeg
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const [dir, out, fpsArg] = process.argv.slice(2);
const fps = +(fpsArg || 30);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + dir + '/proposal.html');
  await p.waitForFunction(() => window.__ready === true, null, { timeout: 30000 });
  const dur = await p.evaluate(() => window.__duration);
  const n = Math.round(dur * fps);
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => { window.__seek(t); }, i / fps);
    const buf = await p.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 150 === 0) console.log(`frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('done', n, 'frames in', ((Date.now() - t0) / 1000).toFixed(0), 's');
})();
