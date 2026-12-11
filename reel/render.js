// node render.js DATA.json DIR_FRAMES FPS DURACION  → PNG por frame (usa playwright de Node)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [data, dir, fps, dur] = process.argv.slice(2);
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.goto('file://' + path.resolve(__dirname, 'plantilla.html'));
  await pg.evaluate(d => init(d), JSON.parse(fs.readFileSync(data, 'utf8')));
  await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(800);
  const n = Math.round(dur * fps);
  for (let i = 0; i < n; i++) { await pg.evaluate(t => draw(t), i / fps); await pg.screenshot({ path: `${dir}/f${String(i).padStart(5, '0')}.png` }); }
  await b.close();
})();
