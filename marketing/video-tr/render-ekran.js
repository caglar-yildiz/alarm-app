// Kullanım: node render.js  → reklam-tr.mp4 üretir (Playwright + ffmpeg gerekir)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const FPS = 30, DUR = 22;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'reklam-ekran.html'));
  const ff = spawn('ffmpeg', ['-y','-f','image2pipe','-framerate',String(FPS),'-i','-',
    '-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-movflags','+faststart',
    path.join(__dirname, 'reklam-tr-sessiz.mp4')], { stdio: ['pipe','inherit','inherit'] });
  for (let f = 0; f < FPS * DUR; f++) {
    await page.evaluate(t => render(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
})();
