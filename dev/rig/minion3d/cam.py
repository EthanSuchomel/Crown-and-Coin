# game-camera view for previews: rotate the model so the camera (yaw toward the front, pitch down) looks along +x
import numpy as np, cv2, shutil, importlib, grid
def camrot(yaw, pitch):
    a = np.radians(-yaw); b = np.radians(pitch)
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rz = np.array([[np.cos(b), -np.sin(b), 0], [np.sin(b), np.cos(b), 0], [0, 0, 1]])
    return Rz @ Ry
def camview(Q, I, out, yaw=30, pitch=20, S=600, step=0.1, sel=None):
    R = camrot(yaw, pitch); A = Q @ R.T
    return grid.gridview(A, I, np.ones(len(Q), bool) if sel is None else sel, out, 'side', S=S, step=step)
def use(nm): shutil.copy(f'{nm}_UV.npy', 'UV.npy'); shutil.copy(f'{nm}_tex.png', 'tex.png')
