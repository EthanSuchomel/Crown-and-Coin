// rig_build.js: turns a picture, the painted part masks and the joint positions into a rig the runtime plays.
// Used live by the rig editor page; Claude runs the same code to make the arena's final rig, so what Ethan sees in
// the editor's preview is exactly what ships.
(function (G) {
  // body plans. Each lists its pieces back to front, which are the near ones (drawn over the body) and far ones
  // (behind it), and the bones each limb piece hangs from, top to bottom
  const TEMPLATES = {
    quad: {
      order: ['farHind', 'farFront', 'body', 'nearHind', 'nearThigh', 'nearFront'],
      near: ['nearHind', 'nearThigh', 'nearFront'], far: ['farHind', 'farFront'],
      limb: { farHind: ['fThigh', 'fShin', 'fFoot'], farFront: ['fUp', 'fFore', 'fPaw'], nearHind: ['nThigh', 'nShin', 'nFoot'], nearThigh: ['nThigh', 'nShin', 'nFoot'], nearFront: ['nUp', 'nFore', 'nPaw'] },
      weight: 'y', quad: true, attack: 'horns',
    },
    biped: {
      order: ['farLeg', 'farArm', 'body', 'nearLeg', 'nearArm'],
      near: ['nearLeg', 'nearArm'], far: ['farLeg', 'farArm'],
      limb: { farLeg: ['fThigh', 'fShin', 'fMeta', 'fFoot'], nearLeg: ['nThigh', 'nShin', 'nMeta', 'nFoot'], farArm: ['fArm', 'fHand'], nearArm: ['nArm', 'nHand'] },
      weight: 'chain', quad: false, attack: 'attack',
    },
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
    const T = TEMPLATES[cfg.template || 'quad'], ORDER = T.order, NEAR = T.near, FAR = T.far, LIMB = T.limb;
    const W = cfg.w, H = cfg.h, N = W * H, K = cfg.K, soft = opt.soft !== false, R = opt.softPx || 6;
    const fa = new Uint8Array(N), lum = new Float32Array(N);
    for (let i = 0; i < N; i++) { fa[i] = px[i * 4 + 3] > 0; lum[i] = px[i * 4] * .3 + px[i * 4 + 1] * .59 + px[i * 4 + 2] * .11; }
    const m = {};
    for (const k of [...ORDER, 'head', 'jaw']) { const a = new Uint8Array(N), s = masks[k]; if (s) for (let i = 0; i < N; i++) a[i] = s[i] && fa[i]; m[k] = a; }
    const nearAny = new Uint8Array(N); for (const k of NEAR) for (let i = 0; i < N; i++) if (m[k][i]) nearAny[i] = 1;
    if (m.nearThigh && m.nearHind) {   // the lower back leg continues up under the thigh, moving with it, so the knee never opens
      const L = m.nearHind, T_ = m.nearThigh;
      for (let x = 0; x < W; x++) {
        let top = -1; for (let y = 0; y < H; y++) if (L[y * W + x]) { top = y; break; }
        let near = top >= 0; if (!near) for (let d = 1; d <= 8 && !near; d++) for (const xx of [x - d, x + d]) if (xx >= 0 && xx < W) for (let y = 0; y < H; y++) if (L[y * W + xx]) { near = true; top = y; break; }
        if (!near) continue;
        for (let y = Math.max(0, top - 40); y < top; y++) if (T_[y * W + x]) L[y * W + x] = 1;
      }
    }
    const out = {};
    // far legs: the picture, a little darker (further from the light). The art only shows each far leg below the body,
    // so its top is continued up to the hip/shoulder with the leg's own skin (mirrored upward). That hidden top stays
    // behind the body however the leg swings, so no cut-off edge ever comes into view
    const hideAt = new Uint8Array(N);   // where the body covers, filled top to bottom in each column (no holes from brush strokes)
    for (let x = 0; x < W; x++) { let a = -1, b = -1; for (let y = 0; y < H; y++) if (m.body[y * W + x]) { if (a < 0) a = y; b = y; } if (a >= 0) for (let y = a; y <= b; y++) hideAt[y * W + x] = 1; }
    for (let i = 0; i < N; i++) if (nearAny[i]) hideAt[i] = 1;
    const farSrc = {};
    for (const k of FAR) {
      const M = m[k], S = new Int32Array(N).fill(-1);
      for (let i = 0; i < N; i++) if (M[i]) S[i] = i;
      let y0 = -1; for (let y = 0; y < H && y0 < 0; y++) for (let x = 0; x < W; x++) if (M[y * W + x]) { y0 = y; break; }
      if (y0 >= 0) {
        // interior skin of the leg's upper part (no outline, no pale belly band) to paint the hidden top with
        const inner = new Uint8Array(N);
        for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
          const i = y * W + x; if (!M[i] || nearAny[i] || lum[i] < 55 || lum[i] > 150) continue;
          let ok = true; for (let d = 1; d <= 3 && ok; d++) ok = (x - d >= 0 && M[i - d]) && (x + d < W && M[i + d]) && (y - d >= 0 && M[i - d * W]) && (y + d < H && M[i + d * W]);
          if (ok) inner[i] = 1;
        }
        // where this far leg was painted in under a near leg, the art shows the near leg: paint it with this leg's own
        // skin instead (mirrored from its visible side), with an outline along that painted edge
        const painted = new Uint8Array(H);
        for (let y = 0; y < H; y++) {
          let a = -1, b = -1; for (let x = 0; x < W; x++) { const i = y * W + x; if (M[i] && !nearAny[i]) { if (a < 0) a = x; b = x; } }
          let any = false;
          for (let x = 0; x < W; x++) {
            const i = y * W + x; if (!(M[i] && nearAny[i])) continue; any = true;
            const edge = !M[i - 1] || !M[i + 1] || !M[i - W] || !M[i + W] || !M[i - 2] || !M[i + 2];
            if (edge) { S[i] = -2; continue; }
            let j = -1;
            if (a >= 0) { let xx = x > b ? b - (x - b) - 3 : x < a ? a + (a - x) + 3 : x; xx = Math.max(a, Math.min(b, xx)); for (let g = 0; g < 16 && !inner[y * W + xx]; g++) xx += xx < (a + b) / 2 ? 1 : -1; if (inner[y * W + xx]) j = y * W + xx; }
            if (j < 0) for (let d = 1; d < 40 && j < 0; d++) for (const yy of [y - d, y + d]) { if (yy < 0 || yy >= H) continue; for (let xx = x - 30; xx <= x + 30; xx++) if (xx >= 0 && xx < W && inner[yy * W + xx]) { j = yy * W + xx; break; } if (j >= 0) break; }
            S[i] = j >= 0 ? j : -1;
          }
          painted[y] = any ? 1 : 0;
        }
        let x0 = W, x1 = -1;
        for (let y = y0; y < Math.min(H, y0 + 45); y++) for (let x = 0; x < W; x++) if (inner[y * W + x]) { if (x < x0) x0 = x; if (x > x1) x1 = x; }
        if (x1 >= x0) {
          const yTop = Math.max(0, Math.round(pos[LIMB[k][0]][1]) - 55);
          const firstInner = x => { for (let y = y0; y < H; y++) if (inner[y * W + x]) return y; return -1; };
          const hipY = Math.round(pos[LIMB[k][0]][1]), cx = (x0 + x1) / 2, hw = (x1 - x0) / 2 + 3;
          for (let x = Math.max(0, x0 - 3); x <= Math.min(W - 1, x1 + 3); x++) {
            let sx = Math.max(Math.min(x0 + 6, x1), Math.min(Math.max(x1 - 6, x0), x)), t = firstInner(sx);
            for (let d = 1; t < 0 && d < 30; d++) { if (sx - d >= x0 && (t = firstInner(sx - d)) >= 0) sx -= d; else if (sx + d <= x1 && (t = firstInner(sx + d)) >= 0) sx += d; }
            if (t < 0) continue;
            const rowsIn = []; for (let y = t; y < Math.min(H, t + 60); y++) if (inner[y * W + sx]) rowsIn.push(y);
            for (let y = yTop; y < H; y++) {
              const i = y * W + x;
              if (M[i] && (y >= t || !hideAt[i])) { if (y >= t) break; else continue; }   // keep the leg's own pixels below its top; above it (hidden by the body) repaint with leg skin
              if (y >= t + 2) break;
              if (y < t) { const f = Math.max(0.45, Math.min(1, (y - hipY) / Math.max(1, t - hipY))); if (Math.abs(x - cx) > hw * (0.45 + 0.55 * f)) continue; }
              if (!hideAt[i] && !M[i]) { if (y >= t) break; continue; }   // only where the body hides it in the art
              S[i] = rowsIn[Math.abs(t - y) % rowsIn.length] * W + sx;
            }
          }
        }
        // sides hidden behind a near leg: rows whose edge runs into a near leg are widened back out to the leg's
        // real width (taken from rows where both edges show), using the leg's own skin mirrored across
        {
          let yb = H - 1; while (yb > 0) { let any = false; for (let x = 0; x < W; x++) if (M[yb * W + x]) { any = true; break; } if (any) break; yb--; }
          const anyPart = i => m.body[i] || nearAny[i] || FAR.some(f => m[f][i]);
          const nearBy = (y, e, dir) => { for (let d = 1; d <= 6; d++) { const x = e + dir * d; if (x < 0 || x >= W) return false; const i = y * W + x; if (nearAny[i]) return true; if (!fa[i] || anyPart(i)) return false; } return false; };
          const A_ = [], B_ = [], good = [];
          for (let y = y0; y <= yb; y++) {
            let a = -1, b = -1; for (let x = 0; x < W; x++) if (M[y * W + x]) { if (a < 0) a = x; b = x; }
            A_.push(a); B_.push(b);
            const hidL = a > 0 && nearBy(y, a, -1), hidR = b >= 0 && nearBy(y, b, 1);
            good.push(a >= 0 && !hidL && !hidR ? b - a + 1 : -1);
          }
          const widthAt = r => { for (let d = 0; d < 200; d++) { const u = r - d, v = r + d; const wu = u >= 0 ? good[u] : -1, wv = v < good.length ? good[v] : -1; if (wu > 0 && wv > 0) return (wu + wv) / 2; if (wu > 0) return wu; if (wv > 0) return wv; } return -1; };
          // a smooth edge across each run of hidden rows: a straight line between the visible rows above and below,
          // pushed out to cover the widest hidden row, finished with an outline like the art's
          const edgeFix = (side) => {
            const E = side > 0 ? B_ : A_, hid = r => E[r] >= 0 && !painted[y0 + r] && nearBy(y0 + r, E[r], side);
            for (let r = 0; r < E.length; r++) {
              if (!hid(r)) continue;
              let r1 = r; while (r1 + 1 < E.length && hid(r1 + 1)) r1++;
              const up = r > 0 ? E[r - 1] : E[r], dn = r1 + 1 < E.length && E[r1 + 1] >= 0 ? E[r1 + 1] : E[r1];
              let push = 0; for (let q = r; q <= r1; q++) { const lin = up + (dn - up) * (q - r + 1) / (r1 - r + 2); push = Math.max(push, side * (E[q] - lin)); }
              for (let q = r; q <= r1; q++) {
                const y = y0 + q, lin = up + (dn - up) * (q - r + 1) / (r1 - r + 2), e = Math.round(lin + side * (push + 3)), a = A_[q], bq = B_[q];
                const mirror = xs => { let xx = Math.max(a, Math.min(bq, xs)); for (let g = 0; g < 16 && !inner[y * W + xx]; g++) xx += xx < (a + bq) / 2 ? 1 : -1; return inner[y * W + xx] ? y * W + xx : -1; };
                for (let x = E[q] - 3 * side; side > 0 ? x <= e : x >= e; x += side) {
                  if (x < 0 || x >= W) break; const i = y * W + x; if (!fa[i]) break;
                  if (side * (e - x) <= 1) { S[i] = -2; continue; }
                  const j = mirror(E[q] - (x - E[q]) - 4 * side); if (j >= 0) S[i] = j;
                }
              }
              r = r1;
            }
          };
          edgeFix(1); edgeFix(-1);
        }
      }
      farSrc[k] = S;
      const o = new Uint8ClampedArray(N * 4);
      for (let i = 0; i < N; i++) { const j = S[i]; if (j === -2) { o[i * 4] = OUTLINE[0]; o[i * 4 + 1] = OUTLINE[1]; o[i * 4 + 2] = OUTLINE[2]; o[i * 4 + 3] = 255; continue; } if (j < 0) continue; o[i * 4] = px[j * 4] * .86; o[i * 4 + 1] = px[j * 4 + 1] * .86; o[i * 4 + 2] = px[j * 4 + 2] * .86; o[i * 4 + 3] = 255; }
      out[k] = o;
    }
    // body: behind the near legs the art never showed anything, so it is painted with the animal's own skin: the belly
    // line runs straight across from the belly on either side, the pale belly stripe is continued along it, and the flank
    // above is mirrored up from the skin just above the leg
    {
      const B = m.body.slice(), o = new Uint8ClampedArray(N * 4);
      const src = new Uint8Array(N);
      for (let i = 0; i < N; i++) src[i] = B[i] && !nearAny[i] && !m.head[i] && !(lum[i] > 165 && i / W < cfg.h * 0.62);
      const bot = new Int32Array(W).fill(-1), top0 = new Int32Array(W).fill(-1);
      for (let x = 0; x < W; x++) for (let y = 0; y < H; y++) if (B[y * W + x]) { if (top0[x] < 0) top0[x] = y; bot[x] = y; }
      const open = new Uint8Array(W); for (let x = 0; x < W; x++) open[x] = bot[x] >= 0 && !nearAny[bot[x] * W + x];
      const nb = Int32Array.from(bot);
      for (let x = 0; x < W; x++) if (bot[x] >= 0 && !open[x]) {
        let l = x - 1; while (l >= 0 && !open[l]) l--; let r = x + 1; while (r < W && !open[r]) r++;
        if (l >= 0 && r < W) nb[x] = Math.round(bot[l] + (bot[r] - bot[l]) * (x - l) / (r - l));
        for (let y = top0[x]; y < H; y++) B[y * W + x] = y <= nb[x] ? 1 : 0;
      }
      const REF = []; for (let x = 0; x < W; x++) if (open[x] && bot[x] > 12) { let ok = true; for (let k = 5; k < 11; k++) if (lum[(bot[x] - k) * W + x] <= 85) ok = false; if (ok) REF.push(x); }
      for (let i = 0; i < N; i++) if (B[i]) { o[i * 4] = px[i * 4]; o[i * 4 + 1] = px[i * 4 + 1]; o[i * 4 + 2] = px[i * 4 + 2]; o[i * 4 + 3] = 255; }
      // what to repaint: the body under the near legs, plus leftover bits of the legs' outlines just outside them
      // (the art drew those lines for the leg; on the body they show as ghost outlines once the leg moves)
      // the belly stripe's average colour at each height above the belly line, from where it shows between the legs
      const band = [];
      for (let k = 0; k < 26; k++) { const cs = [[], [], []]; for (const x of REF) { const y = bot[x] - k; if (y < 0) continue; for (let c = 0; c < 3; c++) cs[c].push(px[(y * W + x) * 4 + c]); } band.push(cs.map(v => v.length ? v.sort((a, b) => a - b)[v.length >> 1] : 128)); }
      const hole = new Uint8Array(N), nearD = new Uint8Array(N);
      { let q = []; for (let i = 0; i < N; i++) if (nearAny[i]) q.push(i);
        for (let d = 1; d <= 4 && q.length; d++) { const nq = []; for (const i of q) { const x = i % W; for (const j of [x > 0 ? i - 1 : -1, x < W - 1 ? i + 1 : -1, i - W, i + W]) if (j >= 0 && j < N && !nearAny[j] && !nearD[j]) { nearD[j] = d; nq.push(j); } } q = nq; } }
      const edgeOfBody = i => { const x = i % W; for (const j of [i - 3, i + 3, i - 3 * W, i + 3 * W]) if (j < 0 || j >= N || !fa[j] || (Math.abs((j % W) - x) > 3)) return true; return false; };
      for (let i = 0; i < N; i++) if (B[i] && (nearAny[i] || (nearD[i] && lum[i] < 70 && !m.head[i] && !edgeOfBody(i)))) hole[i] = 1;
      const good = i => src[i] && !hole[i] && lum[i] >= 50 && !(nearD[i] && lum[i] < 70);
      for (let y = 0; y < H; y++) {
        for (let x = 0; x < W; x++) {
          const i = y * W + x; if (!hole[i]) continue;
          let j = -1; const k = nb[x] - y;
          let xr = -1;
          if (REF.length && k < 26) xr = REF[x % REF.length];   // consecutive columns of the visible stripe, so it runs on smoothly
          if (xr >= 0 && bot[xr] - k >= 0 && k >= 0) { const P_ = band[k], q = ((bot[xr] - k) * W + xr) * 4; for (let c = 0; c < 3; c++) o[i * 4 + c] = P_[c] * 0.75 + px[q + c] * 0.25; continue; }   // the pale belly stripe: its average colour at this height, with a little of its texture
          else {
            // the flank: the skin beside the hole, slid across (not mirrored, so no outline is reflected into it)
            let l = x; while (l > 0 && hole[y * W + l - 1]) l--; let r = x; while (r < W - 1 && hole[y * W + r + 1]) r++;
            const run = r - l + 1;
            for (let extra = 6; extra < 60 && j < 0; extra += 6) {
              const cands = (x - l <= r - x) ? [x - run - extra, x + run + extra] : [x + run + extra, x - run - extra];
              for (const xx of cands) if (xx >= 0 && xx < W && good(y * W + xx)) { j = y * W + xx; break; }
            }
            if (j < 0) for (let dy = 8; dy < 120 && j < 0; dy += 6) { const yy = y - dy; if (yy >= 0 && good(yy * W + x)) j = yy * W + x; }
          }
          if (j >= 0) for (let c = 0; c < 3; c++) o[i * 4 + c] = px[j * 4 + c];
        }
      }
      m.body = B; out.body = o;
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
    // a limb of any direction (arms, wings): each bone owns the pixels nearest its segment, blending where two meet
    function chain(x, y, names) {
      const J = names.map(P), n = names.length, d = [];
      for (let k = 0; k < n; k++) {
        const a = J[k], b = k + 1 < n ? J[k + 1] : [J[k][0] + (J[k][0] - J[Math.max(0, k - 1)][0]) * 0.6, J[k][1] + Math.max(30, (J[k][1] - J[Math.max(0, k - 1)][1]) * 0.6)];
        const vx = b[0] - a[0], vy = b[1] - a[1], L = vx * vx + vy * vy || 1, t = Math.max(0, Math.min(1, ((x - a[0]) * vx + (y - a[1]) * vy) / L));
        d.push(Math.hypot(x - a[0] - t * vx, y - a[1] - t * vy));
      }
      const dm = Math.min(...d), w = {}; let s = 0;
      d.forEach((v, k) => { const e = Math.exp(-((v - dm) ** 2) / 120); if (e > 0.02) { w[names[k]] = e; s += e; } });
      for (const k in w) w[k] /= s; return w;
    }
    const hasJaw = !!P('jaw');
    const wf = (layer, x, y) => {
      x = Math.min(W - 1, Math.max(0, x)); y = Math.min(H - 1, Math.max(0, y));
      if (layer === 'body') return hasJaw && m.jaw[y * W + x] ? { jaw: 1 } : m.head[y * W + x] ? { head: 1 } : spineW(x);
      return T.weight === 'y' ? limb(y, LIMB[layer]) : chain(x, y, LIMB[layer]);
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
    // where the feet stand: the line under the toes is the unit's origin
    let bot = 0; for (let i = 0; i < N; i++) if (fa[i]) bot = Math.max(bot, (i / W) | 0);
    const S2 = v => v.map(q => q * K);
    let feet;
    if (T.quad) {
      const gnd = cfg.ground || { nh: P('nFoot')[1], fh: P('fFoot')[1] };
      const piv = cfg.pivot || [(P('nFoot')[0] + P('nPaw')[0]) / 2, bot];
      feet = { hipN: P('nThigh')[0] * K, hipF: P('fThigh')[0] * K, groundN: gnd.nh * K, groundF: gnd.fh * K, pivot: S2(piv),
        quad: { nh: S2(P('nFoot')), fh: S2(P('fFoot')), nf: S2(P('nPaw')), ff: S2(P('fPaw')) }, stride: cfg.stride || 0.6 };
    } else {
      // two legs: the runtime plants each foot at hip + an offset; these make the resting feet land exactly on the toes
      feet = { hipN: P('nFoot')[0] * K + 42, hipF: P('fFoot')[0] * K - 22, groundN: P('nFoot')[1] * K, groundF: P('fFoot')[1] * K,
        pivot: S2(cfg.pivot || [(P('nFoot')[0] + P('fFoot')[0]) / 2, bot]) };
    }
    const rig = { size: [W * K, H * K], bones, layers: [], tex: {}, quad: T.quad, attack: cfg.attack || T.attack, mouth: null, feet, gait: opt.gait || null };
    // pixels Ethan drew onto a part replace the art there (far parts darken like the rest of them), and count as part of it
    const paint = opt.paint || {};
    for (const k of ORDER) {
      const P_ = paint[k], o = out[k]; if (!P_ || !o) continue; const f = FAR.includes(k) ? 0.86 : 1;
      for (let i = 0; i < N; i++) { const a = P_[i * 4 + 3]; if (!a) continue; if (a === 1) { o[i * 4 + 3] = 0; continue; } o[i * 4] = P_[i * 4] * f; o[i * 4 + 1] = P_[i * 4 + 1] * f; o[i * 4 + 2] = P_[i * 4 + 2] * f; o[i * 4 + 3] = 255; }
    }
    for (const k of ORDER) rig.layers.push({ name: k, depth: 'body', ...mesh(k, out[k]) });
    return { rig, layers: out };
  }
  G.RigBuild = { build, rleDecode, rleEncode, TEMPLATES };
})(typeof window !== 'undefined' ? window : globalThis);
