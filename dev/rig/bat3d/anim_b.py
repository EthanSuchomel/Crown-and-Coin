# Bat wingbeats and attacks for rig_b.py. A beat starts with the wings raised; a quick downstroke (DOWN of the beat),
# then the upstroke with the hand folding back and the wrist drawn in. The wingtips lag the arm (a whip through the
# stroke); the body lifts on each downstroke and the head holds steady.
import numpy as np
from rig_b import Rig, rot, ss
def sm(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
ANIM = {
 'batA': dict(pitch0=8, head0=0, up=62, dn=-72, down=0.45, lag=0.09, lagk=0.55, fold=40, reach=14, sweep=0, lift=0.018, bpitch=3.5, head_k=0.8,
              legs=3, N=16),
 'batB': dict(pitch0=-10, head0=-8, up=40, dn=-102, down=0.45, lag=0.09, lagk=0.55, fold=40, reach=14, sweep=0, lift=0.025, bpitch=3.0, head_k=0.8,
              legs=4, legk=0.45, N=16),
}
class Anim:
    def __init__(self, nm, rig=None):
        self.r = rig or Rig(nm); self.a = dict(ANIM[nm]); r = self.r; c = r.c
        self.sg = {}; self.fs = {}; self.ss_ = {}
        for s in 'nf':
            S, Wr, T2 = r.J[s + 'arm'], r.J[s + 'hand'], np.array(c['T2'][s], float)
            v = T2 - S; self.sg[s] = 1 if (rot(r.ax[s], 10) @ v)[1] > v[1] else -1          # + phi raises the wing
            q = T2 - Wr; self.fs[s] = 1 if (rot(r.nrm[s], 10) @ q) @ r.ax[s] > q @ r.ax[s] else -1   # + fold: tip toward the tail
            q = Wr - S; self.ss_[s] = 1 if (rot(r.nrm[s], 10) @ q) @ r.ax[s] > q @ r.ax[s] else -1
    def phi(self, t):
        a = self.a; t = t % 1.0
        if t < a['down']: return a['up'] + (a['dn'] - a['up']) * sm(t / a['down'])
        return a['dn'] + (a['up'] - a['dn']) * sm((t - a['down']) / (1 - a['down']))
    def wing(self, s, phi, flex=0.0, fold=0.0, sweep=0.0):
        r = self.r
        return {s + 'arm': rot(r.ax[s], self.sg[s] * phi) @ rot(r.nrm[s], self.ss_[s] * sweep),
                s + 'hand': rot(r.ax[s], self.sg[s] * flex) @ rot(r.nrm[s], self.fs[s] * fold)}
    def beat(self, t, amp=1.0):
        a = self.a; t = t % 1.0; ph = self.phi(t) * amp
        flex = (self.phi(t - a['lag']) * amp - ph) * a['lagk']     # the hand trails the arm
        upst = 0.0 if t < a['down'] else np.sin(np.pi * (t - a['down']) / (1 - a['down']))
        # real bats (slow-motion footage / kinematics studies): the wingtips reach forward at the bottom of the downstroke,
        # and the wing folds in on the upstroke, the hand flicking up and back
        dd = min(abs(t - a['down']), abs(t - a['down'] + 1), abs(t - a['down'] - 1))
        fold = a['fold'] * upst - a.get('reach', 0) * np.exp(-(dd / 0.12) ** 2); sweep = a['sweep'] * upst
        lift = a['lift'] * np.sin(2 * np.pi * (t - 0.15)); bp = a['bpitch'] * np.sin(2 * np.pi * (t - 0.3))
        R = {'body': rot((1, 0, 0), a['pitch0'] + bp), 'head': rot((1, 0, 0), -a['head0'] - bp * a['head_k'])}
        for s in 'nf': R.update(self.wing(s, ph, flex, fold, sweep))
        lg = a['legs'] * np.sin(2 * np.pi * (t - 0.2))
        for s in 'nf': R[s + 'leg'] = self.legrot(s, ph) @ rot((1, 0, 0), lg)
        return R, (0, lift, 0)
    def legrot(self, s, ph):   # the membrane pulls the leg along with its wing (Desmodus: the wing's lower edge runs to the leg)
        k = self.a.get('legk', 0.0)
        return rot(self.r.ax[s], self.sg[s] * ph * k) if k else np.eye(3)
    def frames(self):
        n = self.a['N']; out = []
        for i in range(n):
            R, root = self.beat(i / n); out.append(self.r.pose(R, root))
        return out
# attack: 8 frames, the bite on frame 3 (the game's strike is halfway through the lunge). Keys: frame, arm angle, hand
# trail, hand fold, extra body pitch (+ = nose down), root forward / up (GLB units), head pitch (+ = down), legs.
ATK = {
 'batA': [(0, 62, 0, 0, -6, -0.01, 0.01, -8, 0),       # wings raised, reared back
          (1, 30, 14, 0, 4, 0.00, 0.00, -2, 6),        # the downstroke begins, leaning in
          (2, -30, 18, 6, 14, 0.035, -0.01, 14, 10),   # driving forward
          (3, -48, 8, 10, 18, 0.05, -0.015, 24, 12),   # the bite
          (4, -40, -6, 14, 14, 0.045, -0.01, 18, 8),
          (5, -10, -14, 26, 6, 0.025, 0.0, 6, 4),      # pulls back, wings coming up folded
          (6, 30, -10, 24, 0, 0.01, 0.01, 0, 2),
          (7, 55, -4, 8, -2, 0.0, 0.0, -2, 0)],        # back into the wingbeat's start
 # Desmodus: rears up with the wings high, then lunges with the claws thrown forward and bites
 'batB': [(0, 24, 0, 0, -8, -0.015, 0.015, -10, 10),
          (1, 10, 12, 0, -4, -0.01, 0.01, -6, -10),
          (2, -35, 18, 4, 8, 0.04, -0.01, 10, -30),
          (3, -62, 8, 8, 14, 0.07, -0.02, 22, -42),    # claws and fangs strike
          (4, -55, -6, 12, 12, 0.065, -0.015, 18, -38),
          (5, -20, -14, 24, 4, 0.04, 0.0, 6, -25),
          (6, 10, -10, 22, -2, 0.015, 0.01, -2, -8),
          (7, 22, -4, 6, -2, 0.0, 0.0, 0, 0)],
}
def _atk_frames(self):
    out = []; K = ATK[self._nm]; a = self.a
    for (f, ph, fx, fo, bp, fz, fy, hp, lg) in K:
        R = {'body': rot((1, 0, 0), a['pitch0'] + bp), 'head': rot((1, 0, 0), -a['head0'] + hp)}
        for s in 'nf': R.update(self.wing(s, ph, fx, fo, 0))
        for s in 'nf': R[s + 'leg'] = self.legrot(s, ph) @ rot((1, 0, 0), lg)
        out.append(self.r.pose(R, (0, fy, fz)))
    return out
Anim.attack = _atk_frames
_init = Anim.__init__
def _init2(self, nm, rig=None): _init(self, nm, rig); self._nm = nm
Anim.__init__ = _init2
