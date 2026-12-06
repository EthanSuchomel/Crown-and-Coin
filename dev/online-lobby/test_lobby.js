// Not shipped: the online lobby (2 and 3 players) against a stand-in for the shared store. node test_lobby.js index.html OUT/
const { chromium } = require('playwright');
const path = require('path');
const [, , FILE, OUT] = process.argv;
const store = {};
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
  await ctx.exposeFunction('__db', (op, p, d) => {
    if (op === 'get') return store[p] === undefined ? null : store[p];
    if (op === 'set') { store[p] = JSON.parse(JSON.stringify(d)); return true; }
    if (op === 'update') { store[p] = Object.assign({}, store[p] || {}, JSON.parse(JSON.stringify(d))); return true; }
    if (op === 'delete') { delete store[p]; return true; }
    if (op === 'query') return Object.keys(store).filter(k => k.startsWith(p + '/') && store[k][d.f] === d.v).map(k => ({ id: k.slice(p.length + 1), data: store[k] }));
  });
  const mock = uid => `(() => {
    window.__uid=${JSON.stringify(uid)};
    const ref=p=>({ get:async()=>{const r=await __db('get',p); return {exists:r!==null,data:()=>r,metadata:{}};},
      set:d=>__db('set',p,d), update:d=>__db('update',p,d), delete:()=>__db('delete',p), acquire:async()=>({acquired:true}),
      onSnapshot(cb){ let last='~'; const t=setInterval(async()=>{ const r=await __db('get',p), j=JSON.stringify(r); if(j!==last){ last=j; cb({exists:r!==null,data:()=>r,metadata:{}}); } },250); return ()=>clearInterval(t); } });
    const DB={ doc:ref, collection:n=>({ doc:id=>ref(n+'/'+id), where:(f,o,v)=>({ onSnapshot(cb){ let last=''; const t=setInterval(async()=>{ const r=await __db('query',n,{f,v}), j=JSON.stringify(r); if(j!==last){ last=j; cb({docs:r.map(x=>({id:x.id,data:()=>x.data}))}); } },300); return ()=>clearInterval(t); } }) }) };
    window.claude={ use: async n => n==='db'?DB:n==='user'?{id:async()=>window.__uid,can:async()=>true,isOwner:()=>true,canEdit:()=>true}:null };
  })();`;
  const url = 'file://' + path.resolve(FILE);
  const errs = [];
  const page = async uid => { const p = await ctx.newPage(); await p.addInitScript(mock(uid)); p.on('pageerror', e => errs.push(uid + ': ' + e.message)); await p.goto(url); await p.waitForTimeout(1200); await p.click('button[data-scr="online"]'); await p.waitForTimeout(1000); return p; };
  const shot = async (pg, n) => { await pg.waitForTimeout(600); await pg.screenshot({ path: OUT + n + '.png' }); console.log('shot', n); };
  const games = () => Object.keys(store).filter(k => k.startsWith('games/'));
  // ---- 2 players
  const A = await page('userA');
  await A.click('button[data-ol="setup"]'); await A.waitForTimeout(400);
  await shot(A, 'setup');
  await A.click('button[data-map="arena-2p"]');
  await A.click('button[data-fsx="create"]'); await A.waitForTimeout(1500);
  await shot(A, 'lobby_host_alone');
  const code = games()[0].split('/')[1];
  const B = await page('userB');
  await B.fill('#olCode', code); await B.click('#olJoin button[type="submit"]'); await B.waitForTimeout(1500);
  await shot(B, 'lobby_guest');
  const d0 = store['games/' + code]; console.log('picks after join', JSON.stringify([d0.pick0, d0.pick1]));
  // B takes the Robots in purple, A the Mammals in green; A readies first
  await B.click('button[data-ol="lf"][data-fid="robots"]'); await B.click('button[data-ol="lc"][data-c="purple"]');
  await A.waitForTimeout(800);
  await A.click('button[data-ol="lf"][data-fid="mammals"]'); await A.click('button[data-ol="lc"][data-c="green"]');
  await A.waitForTimeout(500);
  console.log('A robots disabled?', await A.$eval('button[data-ol="lf"][data-fid="robots"]', b => b.disabled));
  await A.click('button[data-ol="lready"]'); await A.waitForTimeout(800);
  await shot(A, 'lobby_host_ready');
  await shot(B, 'lobby_guest_before_ready');
  await B.click('button[data-ol="lready"]'); await B.waitForTimeout(3000);
  const d1 = store['games/' + code]; console.log('status', d1.status, 'rev', d1.rev);
  await shot(A, 'game_host'); await shot(B, 'game_guest');
  console.log('host', await A.evaluate(() => [S.map, S.players.map(p => p.faction + '/' + p.col).join(' '), !!NET && NET.entered]));
  console.log('guest', await B.evaluate(() => [S.map, S.players.map(p => p.faction + '/' + p.col).join(' '), !!NET && NET.entered]));
  // ---- 3 players: A makes it, seat 3 the computer; C joins
  await A.evaluate(() => netLeave()); await A.waitForTimeout(800);
  await A.click('button[data-ol="setup"]'); await A.waitForTimeout(400);
  await A.click('button[data-np="3"]'); await A.click('button[data-okind="1:cpu"]');
  await shot(A, 'setup3');
  await A.click('button[data-fsx="create"]'); await A.waitForTimeout(1500);
  const code3 = games().map(k => k.split('/')[1]).find(c => c !== code);
  const C = await page('userC');
  await C.fill('#olCode', code3); await C.click('#olJoin button[type="submit"]'); await C.waitForTimeout(1500);
  await A.waitForTimeout(800);
  await shot(A, 'lobby3_host');
  await A.click('button[data-ol="lf"][data-seat="2"][data-fid="dinos"]').catch(e=>console.log('cpu pick', e.message.slice(0,80)));
  await A.waitForTimeout(500);
  const g3 = store['games/' + code3]; console.log('3p picks', JSON.stringify([g3.pick0, g3.pick1, g3.pick2]));
  await A.click('button[data-ol="lready"]'); await C.waitForTimeout(800);
  await shot(C, 'lobby3_guest');
  const cDis = await C.$('button[data-ol="lready"]:not([disabled])');
  if (cDis) await cDis.click(); else console.log('C ready disabled (clash?)');
  await C.waitForTimeout(3000);
  console.log('3p status', store['games/' + code3].status, 'factions', store['games/' + code3].factions);
  await shot(C, 'game3_guest');
  await A.evaluate(()=>netLeave()); await A.waitForTimeout(1500); await shot(A, 'menu_after');
  console.log('errors', errs.length, errs.slice(0, 5));
  await b.close();
})();
