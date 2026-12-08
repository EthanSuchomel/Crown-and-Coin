// rig_build.js: turns a picture, the painted part masks and the joint positions into a rig the runtime plays.
// Used live by the rig editor page; Claude runs the same code to make the arena's final rig, so what Ethan sees in
// the editor's preview is exactly what ships.
(function (G) {
  const ORDER = ['farHind', 'farFront', 'body', 'nearHind', 'nearThigh', 'nearFront'];
  const NEAR = ['nearHind', 'nearThigh', 'nearFront'], FAR = ['farHind', 'farFront'];
  const LIMB = {
    farHind: ['fThigh', 'fShin', 'fFoot'], farFront: ['fUp', 'fFore', 'fPaw'],
    nearHind: ['nThigh', 'nShin', 'nFoot'], nearThigh: ['nThigh', 'nShin', 'nFoot'], nearFront: ['nUp', 'nFore', 'nPaw'],
  };
  const OUTLINE = [28, 18, 10];

  function rleDecode(s, n) {
    const m = new Uint8Array(n); let p = 0, v = 0;
    for (const t of s.split(',')) { const r = parseInt(t, 36); if (v) m.fill(1, p, p + r); p += r; v ^= 1; }
    return m;
  }
  function rleEncode(m) {
    const out = []; let v = 0, r = 0;
    for (let i = 0; i < m.length; i++) { const b = m[i] ? 1 : 0; if (b === v) r++; else { out.push(r.toString(36)); v = b; r = 1; } }
    out.push(r.toString(36)); return out.join(',');
  }
  const sm = (e0, e1, v) => { const t = Math.min(1, Math.max(0, (v - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };

  // distance (in px, 8-neighbour steps) from each pixel of `inside` to the nearest pixel of `seed`, up to `cap`
  function distTo(seed, inside, W, H, cap) {
    const d = new Uint8Array(W * H).fill(255); let q = [];
    for (let i = 0; i < seed.length; i++) if (seed[i]) { d[i] = 0; q.push(i); }
    for (let k = 1; k <= cap && q.length; k++) {
      const nq = [];
      for (const i of q) {
        const x = i % W, y = (i / W) | 0;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
          const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
          const j = yy * W + xx; if (d[j] !== 255 || !inside[j]) continue; d[j] = k; nq.push(j);
        }
      }
      q = nq;
    }
    return d;
  }

  // cfg: the unit's start data; px: RGBA pixels of the picture; masks: {part: Uint8Array}; pos: {bone: [x, y]} (picture px)
  function build(cfg, px, masks, pos, opt = {}) {
    const W = cfg.w, H = cfg.h, N = W * H, K = cfg.K, soft = opt.soft !== false, R = opt.softPx || 6;
    const fa = new Uint8Array(N), lum = new Float32Array(N);
    for (let i = 0; i < N; i++) { fa[i] = px[i * 4 + 3] > 0; lum[i] = px[i * 4] * .3 + px[i * 4 + 1] * .59 + px[i * 4 + 2] * .11; }
    const m = {};
    for (const k of [...ORDER, 'head']) { const a = new Uint8Array(N), s = masks[k]; if (s) for (let i = 0; i < N; i++) a[i] = s[i] && fa[i]; m[k] = a; }
    const nearAny = new Uint8Array(N); for (const k of NEAR) for (let i = 0; i < N; i++) if (m[k][i]) nearAny[i] = 1;
    const out = {};
    // far legs: the picture, a little darker (further from the light)
    for (const k of FAR) { const o = new Uint8ClampedArray(N * 4); for (let i = 0; i < N; i++) if (m[k][i]) { o[i * 4] = px[i * 4] * .86; o[i * 4 + 1] = px[i * 4 + 1] * .86; o[i * 4 + 2] = px[i * 4 + 2] * .86; o[i * 4 + 3] = 255; } out[k] = o; }
    // body: where a near leg covers it, a shaded copy of the same muscle (seen only at the edges as a leg swings),
    // with the drawn lines inside that patch smoothed away so they can't read as seams
    {
      const o = new Uint8ClampedArray(N * 4), B = m.body;
      for (let i = 0; i < N; i++) if (B[i]) { const k = nearAny[i] ? .72 : 1; o[i * 4] = px[i * 4] * k; o[i * 4 + 1] = px[i * 4 + 1] * k; o[i * 4 + 2] = px[i * 4 + 2] * k; o[i * 4 + 3] = 255; }
      const sh = i => B[i] && nearAny[i];
      for (let y = 3; y < H - 3; y++) for (let x = 3; x < W - 3; x++) {
        const i = y * W + x; if (!sh(i) || lum[i] >= 55) continue;
        if (!(sh(i - 3) && sh(i + 3) && sh(i - 3 * W) && sh(i + 3 * W))) continue;
        for (let r = 1; r < 14; r++) { const j = (x - r >= 0 && sh(i - r) && lum[i - r] >= 55) ? i - r : (x + r < W && sh(i + r) && lum[i + r] >= 55) ? i + r : -1; if (j >= 0) { for (let c = 0; c < 3; c++) o[i * 4 + c] = o[j * 4 + c]; break; } }
      }
      // close the belly with the art's outline where a near leg hangs below it
      for (let y = 2; y < H - 1; y++) for (let x = 0; x < W; x++) {
        const i = y * W + x; if (!B[i] || B[i + W] || !(nearAny[i + W] || nearAny[i])) continue;
        for (let k = 0; k < 3; k++) { const j = i - k * W; if (B[j]) { o[j * 4] = OUTLINE[0]; o[j * 4 + 1] = OUTLINE[1]; o[j * 4 + 2] = OUTLINE[2]; } }
      }
      out.body = o;
    }
    // near legs: the picture. Where a part's edge cuts through skin and the same picture lies underneath, it fades over
    // a few px so no hard line slides across; drawn outlines (dark pixels) stay crisp
    NEAR.forEach((k, idx) => {
      const M = m[k], o = new Uint8ClampedArray(N * 4);
      let d = null;
      if (soft) {
        const seed = new Uint8Array(N);
        for (let i = 0; i < N; i++) {
          if (!fa[i] || M[i]) continue;
          let below = m.body[i] && !nearAny[i];
          for (let j = 0; j < idx && !below; j++) if (m[NEAR[j]][i]) below = true;
          seed[i] = below ? 1 : 0;
        }
        d = distTo(seed, M, W, H, R);
      }
      for (let i = 0; i < N; i++) if (M[i]) {
        o[i * 4] = px[i * 4]; o[i * 4 + 1] = px[i * 4 + 1]; o[i * 4 + 2] = px[i * 4 + 2];
        o[i * 4 + 3] = d && d[i] < R && lum[i] >= 60 ? Math.round(255 * d[i] / R) : 255;
      }
      out[k] = o;
    });
    // skin weights
    const P = n => pos[n];
    const spine = cfg.spine.map(n => [n, P(n)[0]]);
    function spineW(x) {
      if (x <= spine[0][1]) return { [spine[0][0]]: 1 };
      for (let k = 0; k < spine.length - 1; k++) { const [a, xa] = spine[k], [c, xc] = spine[k + 1]; if (x <= xc) { const t = (x - xa) / Math.max(1, xc - xa); return { [a]: 1 - t, [c]: t }; } }
      return { [spine[spine.length - 1][0]]: 1 };
    }
    function limb(y, [up, mid, low], s = 14) {
      const j1 = P(mid)[1], j2 = P(low)[1];
      if (y < j1 - s) return { [up]: 1 };
      if (y < j1 + s) { const k = sm(j1 - s, j1 + s, y); return { [up]: 1 - k, [mid]: k }; }
      if (y < j2 - s) return { [mid]: 1 };
      if (y < j2 + s) { const k = sm(j2 - s, j2 + s, y); return { [mid]: 1 - k, [low]: k }; }
      return { [low]: 1 };
    }
    const wf = (layer, x, y) => {
      x = Math.min(W - 1, Math.max(0, x)); y = Math.min(H - 1, Math.max(0, y));
      if (layer === 'body') return m.head[y * W + x] ? { head: 1 } : spineW(x);
      return limb(y, LIMB[layer]);
    };
    const BI = {}; cfg.bones.forEach(([n], i) => BI[n] = i);
    function mesh(layer, o, step = 8) {
      let x0 = W, x1 = 0, y0 = H, y1 = 0;
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (o[(y * W + x) * 4 + 3]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      if (x1 < x0) return { v: [], w: [], i: [] };
      x0 = Math.max(0, x0 - 3); x1 = Math.min(W, x1 + 4); y0 = Math.max(0, y0 - 3); y1 = Math.min(H, y1 + 4);
      const gx = [], gy = []; for (let x = x0; x < x1; x += step) gx.push(x); gx.push(x1); for (let y = y0; y < y1; y += step) gy.push(y); gy.push(y1);
      const vid = new Map(), V = [], Wt = [], I = [], r = layer === 'body' ? 10 : 5, st = Math.max(1, (r / 2) | 0);
      const v = (ix, iy) => {
        const key = ix * 10000 + iy; if (vid.has(key)) return vid.get(key);
        const x = gx[ix], y = gy[iy]; vid.set(key, V.length); V.push([+(x * K).toFixed(2), +(y * K).toFixed(2)]);
        const acc = {}; let n = 0;
        for (let dy = -r; dy <= r; dy += st) for (let dx = -r; dx <= r; dx += st) { const w = wf(layer, x + dx, y + dy); for (const b in w) acc[b] = (acc[b] || 0) + w[b]; n++; }
        const ws = Object.entries(acc).map(([b, w]) => [w / n, b]).sort((a, b) => b[0] - a[0]).slice(0, 3), s = ws.reduce((t, [w]) => t + w, 0);
        Wt.push(ws.map(([w, b]) => [BI[b], +(w / s).toFixed(3)])); return vid.get(key);
      };
      const opaque = (xa, xb, ya, yb) => { for (let y = Math.max(0, ya - 1); y < Math.min(H, yb + 1); y++) for (let x = Math.max(0, xa - 1); x < Math.min(W, xb + 1); x++) if (o[(y * W + x) * 4 + 3]) return true; return false; };
      for (let iy = 0; iy < gy.length - 1; iy++) for (let ix = 0; ix < gx.length - 1; ix++) {
        if (!opaque(gx[ix], gx[ix + 1], gy[iy], gy[iy + 1])) continue;
        const a0 = v(ix, iy), a1 = v(ix + 1, iy), a2 = v(ix + 1, iy + 1), a3 = v(ix, iy + 1); I.push(a0, a1, a2, a0, a2, a3);
      }
      return { v: V, w: Wt, i: I };
    }
    const bones = cfg.bones.map(([n, , q]) => [n, [P(n)[0] * K, P(n)[1] * K], q ? BI[q] : -1]);
    const rig = {
      size: [W * K, H * K], bones, layers: [], tex: {}, quad: true, attack: cfg.attack, mouth: null,
      feet: {
        hipN: P('nThigh')[0] * K, hipF: P('fThigh')[0] * K, groundN: cfg.ground.nh * K, groundF: cfg.ground.fh * K, pivot: [cfg.pivot[0] * K, cfg.pivot[1] * K],
        quad: { nh: P('nFoot').map(v => v * K), fh: P('fFoot').map(v => v * K), nf: P('nPaw').map(v => v * K), ff: P('fPaw').map(v => v * K) }, stride: cfg.stride,
      },
    };
    for (const k of ORDER) rig.layers.push({ name: k, depth: 'body', ...mesh(k, out[k]) });
    return { rig, layers: out };
  }
  G.RigBuild = { build, rleDecode, rleEncode, ORDER, NEAR, FAR };
})(typeof window !== 'undefined' ? window : globalThis);
