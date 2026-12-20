// Not shipped: a local battle, Mammals against Mythical, with every new 3D unit; records the frames and sheets each unit
// shows, the points it shoots and breathes from, page errors and screenshots.
// node dev/rig/game3d/check/myth_mammal_check.js [out dir] [seconds]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const out = process.argv[2] || '/tmp'; const secs = +(process.argv[3] || 24); const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1400, height: 900 } });
  const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  pg.on('requestfailed', r => errs.push('failed: ' + r.url().slice(-60)));
  await pg.goto('file://' + path.resolve('arena.html')); await pg.waitForTimeout(800);
  await pg.click('button[data-ft="0"][data-fac="Mammals"]').catch(() => {}); await pg.click('button[data-ft="1"][data-fac="Mythical"]').catch(() => {});
  await pg.evaluate(() => { for (const k of ORDER) { COUNTS[0][k] = 0; COUNTS[1][k] = 0; }
    Object.assign(COUNTS[0], { ape: 6, porc: 4, rhino: 2, eleph: 1, bat: 4, gbat: 2 }); Object.assign(COUNTS[1], { minion: 8, mage: 2, minotaur: 3, griffin: 2, dragon: 1 }); });
  await pg.click('#again').catch(() => {});
  await pg.evaluate(() => { window.__fr = {}; window.__sh = {}; window.__pts = []; window.__chg = new Set(); window.__tr = new Set();
    const of = window.shootFrom; window.shootFrom = function (f, x, y, ...a) { if (f.T.artDx != null) window.__pts.push(['shot', f.key, f.face, +(x - f.x).toFixed(2), +(f.y - y).toFixed(2)]); return of.call(this, f, x, y, ...a); };
    const oz = window.zap; window.zap = function (f, pts, ...a) { if (f.T.artDx != null) window.__pts.push(['zap', f.key, f.face, +(pts[0].x - f.x).toFixed(2), +(f.y - pts[0].y).toFixed(2)]); return oz.call(this, f, pts, ...a); };
    setInterval(() => { for (const f of F) { (window.__fr[f.key] = window.__fr[f.key] || new Set()).add(f.frame);
      if (f.sh3) (window.__sh[f.key] = window.__sh[f.key] || new Set()).add(f.sh3 + (f.dead ? '(dead)' : ''));
      if (f.rcharge) window.__chg.add(f.frame); if (f.shoutT > 0) window.__tr.add(f.frame); } }, 15); });
  const shots = [1500, 2600, 4500, 7000, 10000, 14000, 19000, secs * 1000]; let t0 = 0;
  for (const [i, t] of shots.entries()) { await pg.waitForTimeout(t - t0); t0 = t; await pg.locator('#arena').screenshot({ path: out + '/mm_' + i + '.png' }); }
  console.log('frames', await pg.evaluate(() => JSON.stringify(Object.fromEntries(Object.entries(window.__fr).map(([k, v]) => [k, [...v].sort((a, b) => a - b)])))));
  console.log('sheets', await pg.evaluate(() => JSON.stringify(Object.fromEntries(Object.entries(window.__sh).map(([k, v]) => [k, [...v]])))));
  console.log('charge frames', await pg.evaluate(() => JSON.stringify([...window.__chg].sort((a, b) => a - b))), 'trumpet frames', await pg.evaluate(() => JSON.stringify([...window.__tr].sort((a, b) => a - b))));
  console.log('points', await pg.evaluate(() => JSON.stringify(window.__pts.slice(0, 16))));
  console.log('result', await pg.evaluate(() => document.querySelector('#status')?.textContent || ''));
  console.log(errs.length ? errs.slice(0, 20).join('\n') : 'no page errors'); await b.close();
})();
