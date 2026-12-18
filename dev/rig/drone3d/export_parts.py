# Robot Drone v1 mesh: rebuilt smooth body (rebuild_body.py), the lens's glowing centre split off as its own part, the
# mast (static) and the rotor (hub + blades, spins) from the softened rotor (rotor_smooth.py). Writes drone_v1.glb.
import numpy as np, trimesh
from radial_smooth import C0, sph
LENS_DIR = np.array([0.259, 0.035, 0.965]); LENS_DEG = 5.0; SPIN_Y = 0.305
v = np.load('body_v_rb.npy').astype(np.float64); f = np.load('body_f_rb.npy').astype(np.int64)[:, ::-1]
c = v[f].mean(1) - C0; cosang = (c @ LENS_DIR) / np.linalg.norm(c, axis=1)
lens = cosang > np.cos(np.radians(LENS_DEG))
Pr = np.load('rotor_v.npy').astype(np.float64); Ir = np.load('rotor_f.npy').astype(np.int64)[:, ::-1]
low = Pr[:, 1] < 0.178; Pr[low, 1] = 0.150
rot = Pr[Ir].mean(1)[:, 1] > SPIN_Y
def sub(V, F, m):
    F = F[m]; u = np.unique(F); r = -np.ones(len(V), np.int64); r[u] = np.arange(len(u)); return V[u], r[F]
# v2 (Ethan: "better match the coloring and texture of the 2d drone"): per-vertex marks for the material, as colour
# (R = the panel seams, inked black like the drawing's seam lines; G = the dark socket round the lens's glow;
# B = a band along each seam, lit like the drawing's bevelled panel edges)
import cv2
SEAM = np.load('seam_map.npy'); EDGE = np.clip(cv2.GaussianBlur((SEAM > 0.3).astype(np.float32), (0, 0), 3.0) * 2.2, 0, 1)   # a band each side of a seam
def marks(V):
    r, iy, ix = sph(V - C0); s = np.clip(SEAM[iy, ix] * 1.6, 0, 1)
    ang = np.degrees(np.arccos(np.clip(((V - C0) @ LENS_DIR) / np.linalg.norm(V - C0, axis=1), -1, 1)))
    sock = np.clip((12.0 - ang) / 2.0, 0, 1) * np.clip((ang - 4.0) / 1.5, 0, 1)
    c = np.zeros((len(V), 4), np.uint8); c[:, 0] = (s * 255).astype(np.uint8); c[:, 1] = (sock * 255).astype(np.uint8); c[:, 2] = (EDGE[iy, ix] * (1 - s) * 255).astype(np.uint8); c[:, 3] = 255; return c
sc = trimesh.Scene()
for name, (V, F) in (('Body', sub(v, f, ~lens)), ('Lens', sub(v, f, lens)), ('Mast', sub(Pr, Ir, ~rot)), ('Rotor', sub(Pr, Ir, rot))):
    tm = trimesh.Trimesh(V, F, process=False)
    tm.visual = trimesh.visual.ColorVisuals(tm, vertex_colors=marks(V) if name == 'Body' else np.tile([0, 0, 0, 255], (len(V), 1)).astype(np.uint8))
    sc.add_geometry(tm, node_name=name, geom_name=name); print(name, len(V), len(F))
sc.export('drone_v3.glb')
