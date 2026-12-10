# frame (24 fps) of the largest head yaw relative to the chest, from keys_v3n
import numpy as np
exec(open('fk.py').read())
K = np.load(D + 'data/p16/keys_v3n.npy'); best = (0, 0)
for k in range(len(K)):
    R, P = fk(K[k].copy())
    h = R[IX['head']] @ R[IX['spine_05']].T
    y = np.degrees(np.arctan2(h[1, 0], h[0, 0]))
    if abs(y) > abs(best[1]): best = (k, y)
print('key', best[0], 'clip f24', round(best[0] * 24 / 30), 'yaw', round(best[1], 1))
