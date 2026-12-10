# G23 measure: v16 vs v20 blouse in the true pose. Collar = collar island.
import bpy, sys, json, numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g23")
import g23lib as L
arm, O, D = L.setup()
V20 = np.load(L.G23 + "v20_blouse_rest.npy"); V16 = D["blouse"]["V"]; isl = np.load(L.G23 + "island.npy")
mv = np.linalg.norm(V20 - V16, axis=1)
R = {"rest_move_max_cm": float(mv.max() * 100), "move_outside_island_max_cm": float(mv[~isl].max() * 100),
     "non_island_exact_equal": bool(np.array_equal(V20[~isl], V16[~isl]))}


def sdist(tree, P, idx, maxd=0.03):
    out = np.full(len(idx), np.nan)
    for k, i in enumerate(idx):
        loc, nr, fi, d = tree.find_nearest(Vector(P[i]), maxd)
        if loc is not None: out[k] = (Vector(P[i]) - loc).dot(nr)
    return out


for fr, tag in ((None, "rest"), (0, "f0"), (150, "f150"), (240, "f240")):
    X = L.pose_all(D, fr, tags=("body", "face", "card"))
    tb = L.bvh(X["body"], D["body"]["T"]); tf = L.bvh(X["face"], D["face"]["T"]); tc = L.bvh(X["card"], D["card"]["T"])
    for nm, VB in (("v16", V16), ("v20", V20)):
        B = L.pose_all(D, fr, tags=("blouse",), blouseV=VB)["blouse"]
        idx = np.nonzero(isl)[0]; allidx = np.arange(len(B))
        sneck = np.nan_to_num(sdist(tf, B, idx), nan=9); sbody = np.nan_to_num(sdist(tb, B, idx), nan=9)
        s = np.fmin(sneck, sbody)
        sa = np.fmin(np.nan_to_num(sdist(tb, B, allidx), nan=9), np.nan_to_num(sdist(tf, B, allidx), nan=9))
        tB = L.bvh(B, D["blouse"]["T"])
        cs = sdist(tB, X["card"], np.arange(len(X["card"])), 0.02)
        cc = sdist(tc, B, idx, 0.01)
        R.setdefault(tag, {})[nm] = {"collar_poke_neck": int((sneck < 0).sum()), "collar_poke_body": int((sbody < 0).sum()),
                                     "collar_lt_0p3cm": int((s < 0.003).sum()), "collar_min_clear_cm": float(s.min() * 100),
                                     "all_poke_skin": int((sa < 0).sum()), "card_in_blouse": int((cs < 0).sum()),
                                     "collar_in_card_1cm": int((cc < 0).sum())}
        print("M", tag, nm, R[tag][nm], flush=True)
json.dump(R, open(L.G23 + "measure.json", "w"), indent=1)
print("MEASURE DONE")
