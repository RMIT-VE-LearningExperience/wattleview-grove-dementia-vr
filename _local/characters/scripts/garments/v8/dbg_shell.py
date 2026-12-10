import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import v8common as C, v8shape as S, v8garm as G
arm, body = C.load_body(C.DEFAULT_BODY)
F = S.make_fit(body, arm); F.N = S.vertex_normals(F.P, F.tris)
L = S.measure(F, arm); D = G.design(F, L)
P, lab = F.P, F.lab
wide = (np.abs(P[:, 0]) > 0.25) & (P[:, 2] < 0.85) & (P[:, 2] > 0.69)
print("fit wide verts by label", np.bincount(lab[wide], minlength=3))
from mathutils import Vector
wr = {s: L[f"wr_{s}"] for s in "lr"}; el = {s: L[f"el_{s}"] for s in "lr"}
u = {s: (wr[s] - el[s]).normalized() for s in "lr"}
hand = np.zeros(len(P), bool)
for s, sg in (("l", 1), ("r", -1)):
    hand |= (lab == S.ARM) & (np.sign(P[:, 0]) == sg) & (((P - np.array(wr[s])) @ np.array(u[s])) > 0.02)
vm = (F.orig >= 0) & (P[:, 2] > D["hem_z"] - 0.03) & ~hand
used, T = G.region(F, vm)
clear = np.full(len(P), 0.0125)
Q0 = P[used] + F.N[used] * 0.0125
Q = Q0.copy()
src = lab[used] != S.ARM
G.envelope(Q, src, Q, src, D["hem_z"] - 0.03, P[used, 2].max(), L["bust_z"] + 0.01, (0.04, 0.5, 0.40))
d = np.linalg.norm(Q - Q0, axis=1)
i = np.argsort(-d)[:10]
for k in i:
    print("moved %.1f cm" % (d[k] * 100), "from", np.round(Q0[k] * 100, 1), "to", np.round(Q[k] * 100, 1), "lab", lab[used][k])
for z in (0.72, 0.80, 0.90, 1.00, 1.03, 1.06, 1.10):
    m = src & (np.abs(Q[:, 2] - z) < 0.006)
    m0 = src & (np.abs(Q0[:, 2] - z) < 0.006)
    print("z %.2f src x-range before %.1f..%.1f after %.1f..%.1f" % (z, Q0[m0, 0].min() * 100, Q0[m0, 0].max() * 100, Q[m, 0].min() * 100, Q[m, 0].max() * 100))
