import bpy, sys, numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g20")
import g20lib as L
arm, O, D = L.setup()
for fr in (None, 240):
    X = L.pose_all(D, fr, tags=("body", "face"))
    tb = L.bvh(X["body"], D["body"]["T"])
    F = X["face"]; S = L.skin_mats(fr)
    n1 = arm.data.bones["neck_01"]; c = S["neck_01"][:3, :3] @ np.array(n1.head_local) + S["neck_01"][:3, 3]
    # front lower neck/chest zone: below neck_01 head + 6cm, in front
    k = np.nonzero((F[:, 2] < c[2] + 0.03) & (F[:, 1] < c[1] - 0.02) & (np.abs(F[:, 0] - c[0]) < 0.06))[0]
    sd = []
    for i in k:
        loc, nr, fi, d = tb.find_nearest(Vector(F[i]), 0.05)
        if loc is None: continue
        sd.append((Vector(F[i]) - loc).dot(nr) * 100)
    sd = np.array(sd)
    print("FB", fr, "n", len(k), "face-minus-body signed cm: min %.2f p10 %.2f med %.2f p90 %.2f max %.2f  frac<0 %.2f" % (sd.min(), *np.percentile(sd, [10, 50, 90]), sd.max(), (sd < 0).mean()))
    print("FB face zmin cm above neck01", (F[k][:, 2].min() - c[2]) * 100)
