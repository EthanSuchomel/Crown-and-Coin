// Not shipped: a local battle with every 3D Robot unit; records the frames each unit shows, page errors, screenshots.
// node dev/rig/game3d/check/robots_check.js [out dir]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const out = process.argv[2] || '/tmp'; const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1400, height: 900 } });
  const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await pg.goto('file://' + path.resolve('arena.html')); await pg.waitForTimeout(800);
  await pg.click('button[data-ft="0"][data-fac="Robots"]').catch(() => {}); await pg.click('button[data-ft="1"][data-fac="Dinosaurs"]').catch(() => {});
  await pg.evaluate(() => { for (const k of ORDER) { COUNTS[0][k] = 0; COUNTS[1][k] = 0; }
    Object.assign(COUNTS[0], { robot: 8, rarch: 8, rknight: 6, rlong: 3, rtank: 1 }); Object.assign(COUNTS[1], { galli: 8, mega: 2, dilo: 4, bow: 1 }); });
  await pg.click('#again').catch(() => {});
  await pg.evaluate(() => { window.__fr = {}; window.__cf = new Set(); window.__shots = [];
    const of = window.shootFrom; window.shootFrom = function (f, x, y, ...a) { if (f.T.artDx != null) window.__shots.push([f.key, f.face, +(x - f.x).toFixed(2), +(f.y - y).toFixed(2), f.frame]); return of.call(this, f, x, y, ...a); };
    setInterval(() => { for (const f of F) { (window.__fr[f.key] = window.__fr[f.key] || new Set()).add(f.frame); if (f.key === 'rtank') window.__cf.add(f.cframe); } }, 15); });
  const shots = [2500, 6000, 9000, 13000]; let t0 = 0;
  for (const [i, t] of shots.entries()) { await pg.waitForTimeout(t - t0); t0 = t; await pg.locator('#arena').screenshot({ path: out + '/rb_' + i + '.png' }); }
  console.log(await pg.evaluate(() => JSON.stringify(Object.fromEntries(Object.entries(window.__fr).map(([k, v]) => [k, [...v].sort((a, b) => a - b)])))));
  console.log('tank cannon frames', await pg.evaluate(() => JSON.stringify([...window.__cf].sort())));
  console.log('walls', await pg.evaluate(() => WALLS.length));
  console.log('shots', await pg.evaluate(() => JSON.stringify(window.__shots.slice(0, 14))));
  console.log(errs.length ? errs.join('\n') : 'no page errors'); await b.close();
})();
