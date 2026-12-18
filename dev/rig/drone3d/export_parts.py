# Robot Drone v1 mesh: rebuilt smooth body (rebuild_body.py), the lens's glowing centre split off as its own part, the
# mast (static) and the rotor (hub + blades, spins) from the softened rotor (rotor_smooth.py). Writes drone_v1.glb.
import numpy as np, trimesh
from radial_smooth import C0
LENS_DIR = np.array([0.259, 0.035, 0.965]); LENS_DEG = 7.0; SPIN_Y = 0.305
v = np.load('body_v_rb.npy').astype(np.float64); f = np.load('body_f_rb.npy').astype(np.int64)[:, ::-1]
c = v[f].mean(1) - C0; cosang = (c @ LENS_DIR) / np.linalg.norm(c, axis=1)
lens = cosang > np.cos(np.radians(LENS_DEG))
Pr = np.load('rotor_v.npy').astype(np.float64); Ir = np.load('rotor_f.npy').astype(np.int64)[:, ::-1]
low = Pr[:, 1] < 0.178; Pr[low, 1] = 0.150
rot = Pr[Ir].mean(1)[:, 1] > SPIN_Y
def sub(V, F, m):
    F = F[m]; u = np.unique(F); r = -np.ones(len(V), np.int64); r[u] = np.arange(len(u)); return V[u], r[F]
sc = trimesh.Scene()
for name, (V, F) in (('Body', sub(v, f, ~lens)), ('Lens', sub(v, f, lens)), ('Mast', sub(Pr, Ir, ~rot)), ('Rotor', sub(Pr, Ir, rot))):
    sc.add_geometry(trimesh.Trimesh(V, F, process=False), node_name=name, geom_name=name); print(name, len(V), len(F))
sc.export('drone_v1.glb')
