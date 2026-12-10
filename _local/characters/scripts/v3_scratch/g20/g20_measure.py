# G20 measure: v16 vs v19 blouse in the true pose. Collar region = rest z > ZLIM (neck_01 - 6.3 cm).
import bpy, sys, json, numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g20")
import g20lib as L
arm, O, D = L.setup()
V19 = np.load(L.G20 + "v19_blouse_rest.npy"); V16 = D["blouse"]["V"]
ZLIM = np.array(arm.data.bones["neck_01"].head_local)[2] - 0.063
reg = V16[:, 2] > ZLIM
mi = np.zeros(len(V16), int)
for p in O["blouse"].data.polygons:
    for vi in p.vertices: mi[vi] = p.material_index
R = {"ZLIM_m": float(ZLIM), "rest_move_max_cm": float(np.linalg.norm(V19 - V16, axis=1).max() * 100),
     "rest_move_below_zlim_max_cm": float(np.linalg.norm(V19 - V16, axis=1)[~reg].max() * 100)}


def sdist(tree, P, idx, maxd=0.03):
    out = np.full(len(idx), np.nan)
    for k, i in enumerate(idx):
        loc, nr, fi, d = tree.find_nearest(Vector(P[i]), maxd)
        if loc is not None: out[k] = (Vector(P[i]) - loc).dot(nr)
    return out


for fr, tag in ((None, "rest"), (0, "f0"), (150, "f150"), (240, "f240")):
    X = L.pose_all(D, fr, tags=("body", "face", "card"))
    tb = L.bvh(X["body"], D["body"]["T"]); tf = L.bvh(X["face"], D["face"]["T"]); tc = L.bvh(X["card"], D["card"]["T"])
    for nm, VB in (("v16", V16), ("v19", V19)):
        B = L.pose_all(D, fr, tags=("blouse",), blouseV=VB)["blouse"]
        idx = np.nonzero(reg)[0]; allidx = np.arange(len(B))
        s = np.fmin(np.nan_to_num(sdist(tb, B, idx), nan=9), np.nan_to_num(sdist(tf, B, idx), nan=9))
        sa = np.fmin(np.nan_to_num(sdist(tb, B, allidx), nan=9), np.nan_to_num(sdist(tf, B, allidx), nan=9))
        # cardigan vs blouse: cardigan verts inside the blouse (blouse poking out), within 2 cm
        tB = L.bvh(B, D["blouse"]["T"])
        cs = sdist(tB, X["card"], np.arange(len(X["card"])), 0.02)
        # collar verts inside the cardigan within 1 cm (collar cut by the cardigan neck edge)
        cc = sdist(tc, B, np.nonzero(reg & (mi == 1))[0], 0.01)
        R.setdefault(tag, {})[nm] = {"collar_poke_skin": int((s < 0).sum()), "collar_lt_0p3cm": int((s < 0.003).sum()),
                                     "collar_min_clear_cm": float(s.min() * 100), "all_poke_skin": int((sa < 0).sum()),
                                     "card_in_blouse": int((cs < 0).sum()), "collar_in_card_1cm": int((cc < 0).sum())}
        print("M", tag, nm, R[tag][nm])
json.dump(R, open(L.G20 + "measure.json", "w"), indent=1)
print("MEASURE DONE")
