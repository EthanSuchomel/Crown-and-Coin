// ---- Megaraptor rig: a skinned mesh skeleton with procedural animation (PixiJS 7) ----
// The OpenArt picture is cut into layers (far arm, far leg, body, near thigh, near leg, near arm). Each layer is a
// triangle mesh whose corners follow 1-3 bones. Poses come from code each frame: the legs use two-bone IK so the feet
// stay planted on the ground, and everything else (tail, neck, head, jaw, arms) follows the body with lag.
const TAU = Math.PI * 2;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => t * t * (3 - 2 * t);
const easeOut = t => 1 - (1 - t) * (1 - t);
const easeIn = t => t * t;
// piecewise keyframes: [[t, value], ...] with smooth interpolation
function keys(k, t) {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) if (t <= k[i][0]) { const [t0, v0] = k[i - 1], [t1, v1] = k[i]; return lerp(v0, v1, ease((t - t0) / (t1 - t0))); }
  return k[k.length - 1][1];
}

class Rig {
  constructor(data, color, scale) {
    this.d = data; this.scale = scale;
    this.root = new PIXI.Container();        // placed in the world
    this.body = new PIXI.Container();        // flipped for facing, flashed when hit
    this.root.addChild(this.body);
    this.bones = data.bones.map(([name, p, parent]) => ({ name, p, parent, rot: 0 }));
    this.B = {}; this.bones.forEach((b, i) => this.B[b.name] = i);
    this.M = this.bones.map(() => [1, 0, 0, 1, 0, 0]);
    this.layers = data.layers.map(L => {
      const tex = PIXI.Texture.from(data.tex[L.name][color]);
      const n = L.v.length, rest = new Float32Array(n * 2), uv = new Float32Array(n * 2);
      L.v.forEach(([x, y], i) => { rest[i * 2] = x; rest[i * 2 + 1] = y; uv[i * 2] = x / data.size[0]; uv[i * 2 + 1] = y / data.size[1]; });
      const mesh = new PIXI.SimpleMesh(tex, new Float32Array(rest), uv, new Uint16Array(L.i));
      mesh.autoUpdate = true;
      this.body.addChild(mesh);
      return { L, mesh, rest };
    });
    this.flash = new PIXI.ColorMatrixFilter(); this.flashAmt = 0; this.body.filters = null;
    this.bonesG = new PIXI.Graphics(); this.body.addChild(this.bonesG); this.showBones = false;
    this.body.scale.set(scale);
    const pv = (data.feet && data.feet.pivot) || [224, 190]; this.body.pivot.set(pv[0], pv[1]);   // the feet line under the hips is the unit's origin
    useFeet(data);
  }
  setFacing(dir) { this.body.scale.x = this.scale * dir; }
  // pose: {rx, ry, rr, sx, sy, rot:{bone:angle}}
  solve(pose) {
    const bs = this.bones;
    for (const b of bs) b.rot = pose.rot[b.name] || 0;
    for (let i = 0; i < bs.length; i++) {
      const b = bs[i], [px, py] = b.p;
      const c = Math.cos(b.rot), s = Math.sin(b.rot);
      let a = c, bb = s, cc = -s, d = c;
      if (i === 0) { a *= pose.sx; bb *= pose.sx; cc *= pose.sy; d *= pose.sy; }
      // local = T(p) R S T(-p)
      const lx = px - (a * px + cc * py) + (i === 0 ? pose.rx : 0), ly = py - (bb * px + d * py) + (i === 0 ? pose.ry : 0);
      const L = [a, bb, cc, d, lx, ly];
      this.M[i] = b.parent < 0 ? L : mul(this.M[b.parent], L);
    }
  }
  // world position of a point at a bone's rest pivot after its parent's transform
  pivotWorld(i) { const b = this.bones[i]; const M = b.parent < 0 ? [1, 0, 0, 1, 0, 0] : this.M[b.parent]; return ap(M, b.p[0], b.p[1]); }
  worldRot(i) { let r = 0; for (let j = i; j >= 0; j = this.bones[j].parent) r += this.bones[j].rot; return r; }
  skin() {
    const M = this.M;
    for (const { L, mesh, rest } of this.layers) {
      const out = mesh.verticesBuffer.data, W = L.w;
      for (let k = 0; k < W.length; k++) {
        const x = rest[k * 2], y = rest[k * 2 + 1]; let ox = 0, oy = 0;
        for (const [bi, w] of W[k]) { const m = M[bi]; ox += w * (m[0] * x + m[2] * y + m[4]); oy += w * (m[1] * x + m[3] * y + m[5]); }
        out[k * 2] = ox; out[k * 2 + 1] = oy;
      }
    }
    const g = this.bonesG; g.clear();
    if (this.showBones) {
      for (let i = 0; i < this.bones.length; i++) {
        const b = this.bones[i]; const [x, y] = ap(this.M[i], b.p[0], b.p[1]);
        if (b.parent >= 0) { const pb = this.bones[b.parent]; const [px, py] = ap(this.M[b.parent], pb.p[0], pb.p[1]); g.lineStyle(2 / this.scale, 0xffe14d, .9).moveTo(px, py).lineTo(x, y); }
        g.lineStyle(0).beginFill(0xff4d6d).drawCircle(x, y, 3 / this.scale).endFill();
      }
    }
  }
  setFlash(v) {
    this.flashAmt = v;
    if (v <= 0.01) { this.body.filters = null; return; }
    const f = this.flash, k = v;
    f.matrix = [1 - k * .3, 0, 0, 0, k, 0, 1 - k * .3, 0, 0, k, 0, 0, 1 - k * .3, 0, k, 0, 0, 0, 1, 0];
    this.body.filters = [f];
  }
}
function mul(A, B) { return [A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1], A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3], A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5]]; }
function ap(M, x, y) { return [M[0] * x + M[2] * y + M[4], M[1] * x + M[3] * y + M[5]]; }

// two-bone IK for one leg: sets thigh / shin / foot rotations so the ankle reaches (tx, ty) and the foot has world
// angle footAng (radians from its rest angle)
function legIK(rig, pose, thigh, shin, foot, tx, ty, footAng, lim, flip) {
  const bs = rig.bones, iT = rig.B[thigh], iS = rig.B[shin], iF = rig.B[foot];
  rig.solve(pose);   // parents are posed; the hip's world position
  const [hx, hy] = rig.pivotWorld(iT);
  const K = bs[iS].p, A = bs[iF].p, Hp = bs[iT].p;
  const v1 = [K[0] - Hp[0], K[1] - Hp[1]], v2 = [A[0] - K[0], A[1] - K[1]];
  const L1 = Math.hypot(...v1), L2 = Math.hypot(...v2);
  let dx = tx - hx, dy = ty - hy, d = Math.hypot(dx, dy);
  d = clamp(d, Math.abs(L1 - L2) + 2, L1 + L2 - 0.6);
  const th = Math.atan2(dy, dx), al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
  const parentRot = rig.worldRot(bs[iT].parent);
  // knees point forward (the rest bend)
  // the thigh is kept within a natural swing (a folded thigh would poke out of the back); the shin then reaches
  const r1 = Math.atan2(v1[1], v1[0]) + parentRot;
  const lo = lim ? lim[0] : 0.95, hi = lim ? lim[1] : 0.85;
  const a1 = clamp(flip ? th + al : th - al, r1 - lo, r1 + hi), kx = hx + L1 * Math.cos(a1), ky = hy + L1 * Math.sin(a1);
  const ex = hx + d * Math.cos(th), ey = hy + d * Math.sin(th);
  const a2 = Math.atan2(ey - ky, ex - kx);
  pose.rot[thigh] = a1 - Math.atan2(v1[1], v1[0]) - parentRot;
  pose.rot[shin] = (a2 - Math.atan2(v2[1], v2[0])) - (a1 - Math.atan2(v1[1], v1[0]));
  pose.rot[foot] = footAng - (parentRot + pose.rot[thigh] + pose.rot[shin]);
}

// a digitigrade leg (thigh, shin, the long ankle bone, toes): the toes are planted at (tx, ty); the ankle bone leans by
// `tilt` from its rest angle (toes trail behind when the foot lifts), and the thigh and shin reach the ankle
function legIK3(rig, pose, thigh, shin, meta, foot, tx, ty, footAng, lim) {
  const bs = rig.bones, M_ = bs[rig.B[meta]].p, F_ = bs[rig.B[foot]].p, m = [F_[0] - M_[0], F_[1] - M_[1]];
  const tilt = footAng * 0.85, c = Math.cos(tilt), s = Math.sin(tilt);
  const hx = tx - (c * m[0] - s * m[1]), hy = ty - (s * m[0] + c * m[1]);
  legIK(rig, pose, thigh, shin, meta, hx, hy, tilt, lim);
  pose.rot[foot] = footAng * 0.5 - tilt;
}
// ---- the animations ----
// every state returns a pose for time t (seconds since it began); the controller blends between states
let GROUND_N = 158, GROUND_F = 163;   // ankle heights when planted (rig units); set from the rig's data
let HIP_N = 224, HIP_F = 232;
function useFeet(d) { if (d.feet) { GROUND_N = d.feet.groundN; GROUND_F = d.feet.groundF; HIP_N = d.feet.hipN; HIP_F = d.feet.hipF; } }
function basePose() { return { rx: 0, ry: 0, rr: 0, sx: 1, sy: 1, rot: {}, feet: null }; }
function gait(t, o) {
  // o: {cycle, stride, lift, stance, bob, pitch, tail, head}
  const p = basePose(), ph = (t / o.cycle) % 1;
  p.ry = -o.bob * Math.cos(ph * TAU * 2) + o.drop;
  p.rx = o.lean;
  p.rot.root = o.pitch + Math.sin(ph * TAU * 2 + 0.6) * o.pitchAmp;
  p.rot.chest = Math.sin(ph * TAU * 2 + 1.2) * o.pitchAmp * 0.6;
  p.rot.neck = -p.rot.root * 0.6 + Math.sin(ph * TAU * 2 + 2) * o.head;
  p.rot.head = -p.rot.root * 0.4 - Math.sin(ph * TAU * 2 + 2.4) * o.head * 0.8;
  p.rot.jaw = o.jaw;
  // the tail swings as a wave (each bone a little later than the one before)
  ['tail1', 'tail2', 'tail3', 'tail4'].forEach((b, k) => p.rot[b] = Math.sin(ph * TAU * 2 - 0.9 - k * 0.7) * o.tail * (0.5 + k * 0.25) + o.tailUp);
  p.rot.nArm = Math.sin(ph * TAU + Math.PI) * o.arm - 0.05; p.rot.nHand = Math.sin(ph * TAU + Math.PI - 0.8) * o.arm * 0.8;
  p.rot.fArm = Math.sin(ph * TAU) * o.arm - 0.05; p.rot.fHand = Math.sin(ph * TAU - 0.8) * o.arm * 0.8;
  const c = -8, S = o.stride;
  const foot = (q, ground) => {
    if (q < o.stance) { const u = q / o.stance; return { x: c + S / 2 - S * u, y: ground, a: u > .8 ? (u - .8) * 1.4 : 0, down: q < 0.02 }; }
    const u = (q - o.stance) / (1 - o.stance), e = ease(u);
    return { x: c - S / 2 + S * e, y: ground - o.lift * Math.sin(Math.PI * u), a: 0.55 * Math.sin(Math.PI * u) - 0.1 * u, down: false };
  };
  const qn = ph, qf = (ph + 0.5) % 1;
  p.feet = { n: foot(qn, GROUND_N), f: foot(qf, GROUND_F), phase: ph, speed: S / (o.stance * o.cycle) };
  if (o.routes) {   // a unit's own foot routes: each foot steps around its own resting spot, shifted (dx), longer or shorter
    // (len) and higher or lower (lift) as set in the rig editor. Four legs also give the front pair its own timing and lift
    const R = o.routes, fp = o.frontPhase ?? 0.5, fl = o.quad ? (o.frontLift ?? 0.6) : 1, toe = o.quad ? (o.toe ?? 0.35) : 1;
    const at = (q, g, base, lift, r) => { r = r || {}; const f = foot(((q % 1) + 1) % 1, g); return { x: base + (f.x - c) * (r.len ?? 1) + (r.dx || 0), y: g - (g - f.y) * lift * (r.lift ?? 1), a: f.a * toe, down: f.down }; };
    p.feet.n = at(qn, GROUND_N, -42, 1, o.quad ? R.nh : R.n); p.feet.f = at(qf, GROUND_F, 22, 1, o.quad ? R.fh : R.f);
    const L = o.quad ? [R.nh, R.fh] : [R.n, R.f], avg = L.reduce((t, r) => t + ((r && r.len) ?? 1), 0) / L.length;
    p.feet.speed *= avg;
    if (o.quad) { p.feet.fn = at(ph + fp, GROUND_N, -42, fl, R.nf); p.feet.ff = at(ph + 0.5 + fp, GROUND_F, 22, fl, R.ff); p.feet.tuned = true; }
  }
  return p;
}
function tuneGait(b, G, run, quad) {
  const o = { ...b, quad };
  if (G.cycle) o.cycle = G.cycle * (run ? 0.55 : 1);
  if (G.stride != null) o.stride = G.stride * (run ? 1.15 : 1);
  if (G.lift != null) o.lift = G.lift * (run ? 1.3 : 1);
  if (G.stance != null) o.stance = run ? Math.max(0.36, G.stance - 0.18) : G.stance;
  if (G.bob != null) o.bob = G.bob * (run ? 1.8 : 1);
  o.frontPhase = G.frontPhase ?? 0.5; o.frontLift = G.frontLift ?? 0.6; o.toe = G.toe ?? 0.35; o.routes = G.routes || {};
  return o;
}
// a four-legged pose in one form: every foot placed from its resting spot. Poses from the shared moves (idle, attacks)
// only move two feet, so the front pair follows the opposite hind foot, as the rig always did
function quadFeet(p, st) {
  if (p.feet.tuned) return p;
  const F = p.feet, n = { x: -42 + (F.n.x + 42) * st, y: GROUND_N + (F.n.y - GROUND_N) * st, a: F.n.a * 0.35 }, f = { x: 22 + (F.f.x - 22) * st, y: GROUND_F + (F.f.y - GROUND_F) * st, a: F.f.a * 0.35 };
  return { ...p, ry: p.ry * 0.35, feet: { ...F, n, f, fn: { x: -42 + (f.x - 22), y: GROUND_N + (f.y - GROUND_F) * 0.6, a: 0 }, ff: { x: 22 + (n.x + 42), y: GROUND_F + (n.y - GROUND_N) * 0.6, a: 0 }, tuned: true } };
}
const ANIM = {
  idle: { loop: true, pose(t) {
    const p = basePose(), br = Math.sin(t * TAU / 2.6);
    p.ry = 1.6 * br + 1; p.rot.root = -0.015 * br; p.rot.chest = 0.02 * br;
    const look = Math.sin(t * 0.9) * 0.06 + Math.sin(t * 2.3) * 0.02;
    p.rot.neck = -0.02 * br + look * 0.5; p.rot.head = look - 0.02; p.rot.jaw = 0;
    ['tail1', 'tail2', 'tail3', 'tail4'].forEach((b, k) => p.rot[b] = Math.sin(t * 1.3 - k * 0.6) * 0.03 * (1 + k * .5) - 0.01 * br);
    p.rot.nArm = 0.04 * br; p.rot.nHand = 0.06 * br; p.rot.fArm = 0.03 * br; p.rot.fHand = 0.05 * br;
    p.feet = { n: { x: -42, y: GROUND_N, a: 0 }, f: { x: 22, y: GROUND_F, a: 0 }, phase: 0, speed: 0 };
    return p; } },
  walk: { loop: true, g: { cycle: 0.95, stride: 74, lift: 18, stance: 0.6, bob: 2.5, drop: 2, lean: 0, pitch: 0.02, pitchAmp: 0.015, tail: 0.05, tailUp: 0, head: 0.03, arm: 0.12, jaw: 0 }, pose(t) { return gait(t, this.g); } },
  run: { loop: true, g: { cycle: 0.5, stride: 84, lift: 24, stance: 0.42, bob: 5, drop: 8, lean: 6, pitch: 0.09, pitchAmp: 0.03, tail: 0.07, tailUp: -0.04, head: 0.05, arm: 0.28, jaw: 0.1 }, pose(t) { return gait(t, this.g); } },
  attack: { loop: false, dur: 0.78, hitAt: 0.36, pose(t) {
    const u = t / 0.78, p = basePose();
    // wind up (lean back, head up, jaws open) → lunge and snap → recover
    p.rx = keys([[0, 0], [0.3, -12], [0.42, 26], [0.55, 24], [1, 0]], u);
    p.ry = keys([[0, 1], [0.3, -3], [0.42, 6], [0.6, 5], [1, 1]], u);
    p.rot.root = keys([[0, 0], [0.3, -0.1], [0.42, 0.14], [0.6, 0.11], [1, 0]], u);
    p.rot.chest = keys([[0, 0], [0.3, -0.06], [0.42, 0.08], [1, 0]], u);
    p.rot.neck = keys([[0, 0], [0.3, -0.18], [0.42, 0.22], [0.6, 0.16], [1, 0]], u);
    p.rot.head = keys([[0, 0], [0.3, -0.2], [0.42, 0.2], [0.6, 0.12], [1, 0]], u);
    p.rot.jaw = keys([[0, 0], [0.26, 0.5], [0.4, 0.52], [0.45, 0], [1, 0]], u);   // gape, then snap shut on the strike
    p.rot.nArm = keys([[0, 0], [0.3, 0.45], [0.44, -0.7], [0.6, -0.55], [1, 0]], u); p.rot.nHand = keys([[0, 0], [0.3, 0.35], [0.44, -0.5], [1, 0]], u);
    p.rot.fArm = keys([[0, 0], [0.32, 0.4], [0.46, -0.65], [0.62, -0.5], [1, 0]], u); p.rot.fHand = keys([[0, 0], [0.32, 0.3], [0.46, -0.45], [1, 0]], u);
    ['tail1', 'tail2', 'tail3', 'tail4'].forEach((b, k) => p.rot[b] = keys([[0, 0], [0.3 + k * .03, 0.06], [0.45 + k * .04, -0.12], [0.7, 0.03], [1, 0]], u) * (1 + k * 0.3));
    p.feet = { n: { x: -42, y: GROUND_N, a: 0 }, f: { x: 22 + keys([[0, 0], [0.4, 0], [0.5, 14], [0.8, 14], [1, 0]], u), y: GROUND_F - keys([[0, 0], [0.38, 0], [0.44, 10], [0.5, 0], [1, 0]], u), a: 0 }, phase: 0, speed: 0 };
    return p; } },
  horns: { loop: false, dur: 1.0, hitAt: 0.5, pose(t) {
    const u = t / 1.0, p = basePose();
    // lowers its frill and horns, rocks back on its haunches, charges forward and hooks the horns up on impact
    p.rx = keys([[0, 0], [0.3, -10], [0.5, 26], [0.62, 22], [1, 0]], u);
    p.ry = keys([[0, 0], [0.3, 3], [0.5, 2], [1, 0]], u);
    p.rot.root = keys([[0, 0], [0.3, -0.03], [0.5, 0.05], [0.7, 0.02], [1, 0]], u);
    p.rot.chest = keys([[0, 0], [0.3, 0.06], [0.5, 0.08], [0.7, 0.03], [1, 0]], u);
    p.rot.neck = keys([[0, 0], [0.28, 0.16], [0.48, 0.2], [0.58, -0.06], [0.8, 0.02], [1, 0]], u);
    p.rot.head = keys([[0, 0], [0.28, 0.2], [0.48, 0.24], [0.56, -0.18], [0.75, -0.06], [1, 0]], u);
    ['tail1', 'tail2', 'tail3', 'tail4'].forEach((b, k) => p.rot[b] = keys([[0, 0], [0.3 + k * .03, -0.04], [0.5 + k * .04, 0.08], [0.75, -0.02], [1, 0]], u) * (1 + k * 0.3));
    p.feet = { n: { x: -42 + keys([[0, 0], [0.3, -6], [0.5, 14], [0.7, 14], [1, 0]], u), y: GROUND_N - keys([[0, 0], [0.36, 0], [0.42, 8], [0.48, 0], [1, 0]], u), a: 0 },
      f: { x: 22 + keys([[0, 0], [0.3, -4], [0.46, 18], [0.7, 18], [1, 0]], u), y: GROUND_F - keys([[0, 0], [0.4, 0], [0.46, 8], [0.52, 0], [1, 0]], u), a: 0 }, phase: 0, speed: 0 };
    return p; } },
  headbutt: { loop: false, dur: 0.86, hitAt: 0.46, pose(t) {
    const u = t / 0.86, p = basePose();
    // drops its head so the dome points forward, rocks back, then rams forward and recoils from the impact
    p.rx = keys([[0, 0], [0.3, -14], [0.46, 34], [0.52, 26], [0.7, 16], [1, 0]], u);
    p.ry = keys([[0, 1], [0.3, 6], [0.46, 3], [0.6, 2], [1, 1]], u);
    p.rot.root = keys([[0, 0], [0.3, 0.08], [0.46, 0.2], [0.6, 0.13], [1, 0]], u);
    p.rot.chest = keys([[0, 0], [0.3, 0.1], [0.46, 0.18], [0.6, 0.12], [1, 0]], u);
    p.rot.neck = keys([[0, 0], [0.24, 0.42], [0.46, 0.5], [0.56, 0.42], [0.8, 0.18], [1, 0]], u);   // the whole neck swings down
    p.rot.head = keys([[0, 0], [0.24, 0.3], [0.46, 0.36], [0.5, 0.3], [0.8, 0.12], [1, 0]], u);   // the head tips only a little more, dome first
    p.rot.jaw = 0;
    p.rot.nArm = keys([[0, 0], [0.3, -0.2], [0.5, 0.3], [1, 0]], u); p.rot.fArm = keys([[0, 0], [0.32, -0.2], [0.52, 0.3], [1, 0]], u);
    ['tail1', 'tail2', 'tail3', 'tail4'].forEach((b, k) => p.rot[b] = keys([[0, 0], [0.3 + k * .03, -0.05], [0.48 + k * .04, 0.1], [0.7, -0.03], [1, 0]], u) * (1 + k * 0.3));
    p.feet = { n: { x: -42 + keys([[0, 0], [0.3, -6], [0.46, 18], [0.6, 18], [1, 0]], u), y: GROUND_N - keys([[0, 0], [0.36, 0], [0.42, 10], [0.48, 0], [1, 0]], u), a: 0 },
      f: { x: 22 + keys([[0, 0], [0.3, -4], [0.44, 22], [0.6, 22], [1, 0]], u), y: GROUND_F, a: 0 }, phase: 0, speed: 0 };
    return p; } },
  spit: { loop: false, dur: 0.9, hitAt: 0.44, pose(t) {
    const u = t / 0.9, p = basePose();
    // rears back with the jaws gaping, then thrusts the head forward and spits
    p.rx = keys([[0, 0], [0.36, -10], [0.5, 14], [0.64, 10], [1, 0]], u);
    p.ry = keys([[0, 1], [0.36, -4], [0.5, 3], [1, 1]], u);
    p.rot.root = keys([[0, 0], [0.36, -0.08], [0.5, 0.06], [1, 0]], u);
    p.rot.chest = keys([[0, 0], [0.36, -0.05], [0.5, 0.04], [1, 0]], u);
    p.rot.neck = keys([[0, 0], [0.36, -0.38], [0.5, 0.26], [0.64, 0.16], [1, 0]], u);
    p.rot.head = keys([[0, 0], [0.36, -0.22], [0.5, 0.14], [0.64, 0.04], [1, 0]], u);
    p.rot.jaw = keys([[0, 0], [0.3, 0.25], [0.44, 0.6], [0.6, 0.55], [0.74, 0], [1, 0]], u);
    p.rot.nArm = keys([[0, 0], [0.36, 0.3], [0.5, -0.25], [1, 0]], u); p.rot.nHand = keys([[0, 0], [0.36, 0.25], [0.5, -0.2], [1, 0]], u);
    p.rot.fArm = keys([[0, 0], [0.38, 0.28], [0.52, -0.22], [1, 0]], u); p.rot.fHand = keys([[0, 0], [0.38, 0.22], [0.52, -0.18], [1, 0]], u);
    ['tail1', 'tail2', 'tail3', 'tail4'].forEach((b, k) => p.rot[b] = keys([[0, 0], [0.36 + k * .03, 0.06], [0.52 + k * .04, -0.09], [0.75, 0.02], [1, 0]], u) * (1 + k * 0.3));
    p.feet = { n: { x: -42, y: GROUND_N, a: 0 }, f: { x: 22, y: GROUND_F, a: 0 }, phase: 0, speed: 0 };
    return p; } },
  hit: { loop: false, dur: 0.42, pose(t) {
    const u = t / 0.42, p = basePose(), k = keys([[0, 0], [0.12, 1], [0.45, 0.45], [1, 0]], u);
    p.rx = -10 * k; p.ry = 3 * k + 1; p.rot.root = -0.1 * k; p.rot.chest = -0.06 * k; p.rot.neck = -0.2 * k; p.rot.head = -0.18 * k + 0.1 * Math.sin(u * 20) * (1 - u);
    p.rot.jaw = 0.3 * k; p.rot.nArm = -0.4 * k; p.rot.fArm = -0.35 * k; p.rot.nHand = -0.3 * k; p.rot.fHand = -0.3 * k;
    ['tail1', 'tail2', 'tail3', 'tail4'].forEach((b, n) => p.rot[b] = 0.08 * keys([[0, 0], [0.18 + n * .04, 1], [0.6, -0.4], [1, 0]], u) * (1 + n * .4));
    p.feet = { n: { x: -42, y: GROUND_N, a: 0 }, f: { x: 22, y: GROUND_F, a: 0 }, phase: 0, speed: 0 };
    return p; } },
  death: { loop: false, dur: 1.7, hold: true, landAt: 0.72, pose(t) {
    const u = Math.min(1, t / 1.7), p = basePose();
    // rears back from the blow, staggers, then the legs slide out and it drops onto its belly; the tail lands last
    p.rx = keys([[0, 0], [0.14, -14], [0.32, -8], [0.46, 2], [1, 2]], u);
    p.ry = keys([[0, 0], [0.14, -7], [0.3, 6], [0.44, 74], [0.48, 82], [0.53, 76], [1, 78]], u);
    p.rot.root = keys([[0, 0], [0.14, -0.22], [0.3, 0.02], [0.44, 0.1], [0.5, 0.06], [1, 0.07]], u);
    p.rot.chest = keys([[0, 0], [0.14, -0.1], [0.44, 0.08], [1, 0.05]], u);
    p.rot.neck = keys([[0, 0], [0.14, -0.38], [0.3, -0.05], [0.47, 0.26], [0.54, 0.14], [0.62, 0.2], [1, 0.18]], u);
    p.rot.head = keys([[0, 0], [0.14, -0.32], [0.47, 0.28], [0.55, 0.14], [1, 0.2]], u);
    p.rot.jaw = keys([[0, 0.04], [0.14, 0.55], [0.4, 0.3], [0.6, 0.18], [1, 0.2]], u);
    p.rot.nArm = keys([[0, 0], [0.14, -0.6], [0.46, 0.2], [0.55, 0.5], [1, 0.55]], u); p.rot.fArm = keys([[0, 0], [0.14, -0.5], [0.46, 0.25], [0.55, 0.55], [1, 0.6]], u);
    p.rot.nHand = keys([[0, 0], [0.5, 0.3], [1, 0.45]], u); p.rot.fHand = keys([[0, 0], [0.5, 0.3], [1, 0.45]], u);
    ['tail1', 'tail2', 'tail3', 'tail4'].forEach((b, k) => p.rot[b] = keys([[0, 0], [0.2, 0.06], [0.46 + k * .03, -0.12 - k * 0.04], [0.6 + k * .05, 0.1 + k * 0.05], [0.72 + k * .04, 0.04], [1, 0.06]], u));
    p.feet = { n: { x: keys([[0, -42], [0.3, -48], [0.46, -84], [1, -88]], u), y: GROUND_N, a: keys([[0, 0], [0.46, 0.5], [1, 0.55]], u) },
      f: { x: keys([[0, 22], [0.25, 30], [0.46, 50], [1, 52]], u), y: GROUND_F, a: keys([[0, 0], [0.46, -0.3], [1, -0.35]], u) }, phase: 0, speed: 0 };
    return p; } },
};
// blends two poses (t from 0 to 1)
function blend(a, b, t) {
  if (t >= 1) return b;
  const p = basePose();
  for (const k of ['rx', 'ry', 'sx', 'sy']) p[k] = lerp(a[k], b[k], t);
  const names = new Set([...Object.keys(a.rot), ...Object.keys(b.rot)]);
  for (const n of names) p.rot[n] = lerp(a.rot[n] || 0, b.rot[n] || 0, t);
  p.feet = { n: mixF(a.feet.n, b.feet.n, t), f: mixF(a.feet.f, b.feet.f, t), phase: b.feet.phase, speed: lerp(a.feet.speed, b.feet.speed, t) };
  if (a.feet.fn && b.feet.fn) { p.feet.fn = mixF(a.feet.fn, b.feet.fn, t); p.feet.ff = mixF(a.feet.ff, b.feet.ff, t); p.feet.tuned = true; }
  return p;
}
const mixF = (a, b, t) => ({ x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), a: lerp(a.a, b.a, t), down: b.down });

// one animated unit: state machine + blending + IK
// where the mouth tip is right now, in the coordinates of container `to`
function mouthPos(u, to) {
  const d = u.rig.d; if (!d.mouth) return null; const [x, y] = ap(u.rig.M[u.rig.B.head], d.mouth[0], d.mouth[1]);
  return to.toLocal(u.rig.body.toGlobal(new PIXI.Point(x, y)));
}
class Unit {
  constructor(data, color, scale) { this.rig = new Rig(data, color, scale); this.state = 'idle'; this.t = 0; this.prev = null; this.blendT = 1; this.onEvent = () => { }; this.lastPh = 0; this.queue = null; }
  play(state, after) {
    if (state === 'attack' && this.rig.d.attack) state = this.rig.d.attack;   // e.g. the Dilophosaurus spits
    if (this.state === 'death' && state !== 'idle') return;
    this.prev = this.cur || this.rawPose(ANIM[this.state], this.t); this.state = state; this.t = 0; this.blendT = 0; this.fired = false; this.landed = false; this.queue = after || null;
  }
  rawPose(A, t) {
    const d = this.rig.d, G = d.gait;
    let p = A.g && G ? gait(t, tuneGait(A.g, G, this.state === 'run', !!d.quad)) : A.pose(t);
    if (G && d.quad) p = quadFeet(p, d.feet.stride || 1);
    return p;
  }
  update(dt) {
    const A = ANIM[this.state]; this.t += dt;
    if (!A.loop && this.t >= A.dur) {
      if (A.hold) this.t = A.dur; else { const nx = this.queue || 'idle'; this.play(nx); return this.update(0); }
    }
    if (A.hitAt && !this.fired && this.t >= A.hitAt) { this.fired = true; this.onEvent('strike'); }
    if (A.landAt && !this.landed && this.t >= A.landAt) { this.landed = true; this.onEvent('land'); }
    let pose = this.rawPose(A, this.t);
    if (this.blendT < 1) { this.blendT = Math.min(1, this.blendT + dt / 0.16); pose = blend(this.prev, pose, ease(this.blendT)); }
    this.cur = pose;
    // footfalls (for dust)
    if (pose.feet.speed > 0) { const ph = pose.feet.phase; if (ph < this.lastPh) this.onEvent('step', 'n'); if (this.lastPh < 0.5 && ph >= 0.5) this.onEvent('step', 'f'); this.lastPh = ph; }
    const r = this.rig;
    const fo = (r.d.feet && r.d.feet.off) || 0, fo2 = (r.d.feet && (r.d.feet.offF ?? r.d.feet.off)) || 0; if (fo || fo2) { pose = { ...pose, feet: { ...pose.feet, n: { ...pose.feet.n, x: pose.feet.n.x + fo }, f: { ...pose.feet.f, x: pose.feet.f.x + fo2 } } }; }   // where this unit's feet stand under its hips
    if (r.d.quad && r.d.gait) {
      const Q = r.d.feet.quad, F = pose.feet;
      const T = { nh: [Q.nh[0] + F.n.x + 42, Q.nh[1] + F.n.y - GROUND_N], fh: [Q.fh[0] + F.f.x - 22, Q.fh[1] + F.f.y - GROUND_F],
        nf: [Q.nf[0] + F.fn.x + 42, Q.nf[1] + F.fn.y - GROUND_N], ff: [Q.ff[0] + F.ff.x - 22, Q.ff[1] + F.ff.y - GROUND_F] };
      legIK(r, pose, 'nThigh', 'nShin', 'nFoot', T.nh[0], T.nh[1], F.n.a);
      legIK(r, pose, 'fThigh', 'fShin', 'fFoot', T.fh[0], T.fh[1], F.f.a, [0.6, 0.85]);
      legIK(r, pose, 'nUp', 'nFore', 'nPaw', T.nf[0], T.nf[1], F.fn.a, [0.7, 0.7], true);
      legIK(r, pose, 'fUp', 'fFore', 'fPaw', T.ff[0], T.ff[1], F.ff.a, [0.7, 0.7], true);
      this.targets = T;
    } else
    if (r.d.quad) {
      // four legs: the hind pair follows the gait's two feet; each front leg moves with the opposite hind leg
      // (diagonal pairs, as large four-legged animals walk and trot); elbows bend backwards
      const Q = r.d.feet.quad, st = r.d.feet.stride || 1;
      pose = { ...pose, ry: pose.ry * 0.35 };   // a heavy body bobs little, so the straight legs stay straight
      const dn = { x: (pose.feet.n.x + 42) * st, y: (pose.feet.n.y - GROUND_N) * st, a: pose.feet.n.a * 0.35 };
      const df = { x: (pose.feet.f.x - 22) * st, y: (pose.feet.f.y - GROUND_F) * st, a: pose.feet.f.a * 0.35 };
      legIK(r, pose, 'nThigh', 'nShin', 'nFoot', Q.nh[0] + dn.x, Q.nh[1] + dn.y, dn.a);
      legIK(r, pose, 'fThigh', 'fShin', 'fFoot', Q.fh[0] + df.x, Q.fh[1] + df.y, df.a, [0.6, 0.85]);
      legIK(r, pose, 'nUp', 'nFore', 'nPaw', Q.nf[0] + df.x, Q.nf[1] + df.y * 0.6, 0, [0.7, 0.7], true);
      legIK(r, pose, 'fUp', 'fFore', 'fPaw', Q.ff[0] + dn.x, Q.ff[1] + dn.y * 0.6, 0, [0.7, 0.7], true);
    } else
    if (r.B.nMeta !== undefined) {
      this.targets = { n: [HIP_N + pose.feet.n.x, pose.feet.n.y], f: [HIP_F + pose.feet.f.x, pose.feet.f.y] };
      legIK3(r, pose, 'nThigh', 'nShin', 'nMeta', 'nFoot', HIP_N + pose.feet.n.x, pose.feet.n.y, pose.feet.n.a);
      legIK3(r, pose, 'fThigh', 'fShin', 'fMeta', 'fFoot', HIP_F + pose.feet.f.x, pose.feet.f.y, pose.feet.f.a, [0.5, 0.85]);
    } else {
    this.targets = { n: [HIP_N + pose.feet.n.x, pose.feet.n.y], f: [HIP_F + pose.feet.f.x, pose.feet.f.y] };
    legIK(r, pose, 'nThigh', 'nShin', 'nFoot', HIP_N + pose.feet.n.x, pose.feet.n.y, pose.feet.n.a);
    legIK(r, pose, 'fThigh', 'fShin', 'fFoot', HIP_F + pose.feet.f.x, pose.feet.f.y, pose.feet.f.a, [0.5, 0.85]);
    }   // the far thigh can't fold up past the back
    r.solve(pose); r.skin();
    return pose;
  }
}
