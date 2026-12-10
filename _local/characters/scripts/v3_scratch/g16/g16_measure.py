# G16 measure: args after --: <blend> <out.json>
# G15 rest measures + test checks, plus per pose (rest/test/test2) poke counts and min clearance split by body part,
# the armpit-zone min per garment and side (test2), cardigan over blouse, and back-panel roughness.
import bpy, sys, json, numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
arm = bpy.data.objects["root"]
G.C.reset_pose(arm)
N = json.load(open(G.P + "scripts/v3_scratch/b15/b15_numbers.json"))
ob = {k: bpy.data.objects[n] for k, n in (("body", "Body"), ("blouse", "Blouse"), ("cardigan", "Cardigan"), ("trousers", "Trousers"))}
for o in ob.values():
    o.hide_viewport = False; o.hide_set(False)
bpy.context.view_layer.update()
objs = {k: G.arrays(o) for k, o in ob.items()}
SOLE = objs["body"][0][:, 2].min()
G.init_slicing(*objs["body"])
R = {"rest": G.measure_rest(arm, objs, SOLE, N), "rest_clear": G.clearance(objs)}
R["rest_extra"] = G.extra_measures(arm, objs, SOLE, N)
side = np.sign(objs["trousers"][0][:, 0])
G.test_pose(arm)
objp = {k: G.arrays(o, posed=True) for k, o in ob.items()}
objp["trousers_side"] = side
R["pose"] = G.posed_checks(objp, SOLE, N)
G.C.reset_pose(arm)

WB, bn = G.weight_matrix(ob["body"])
ARMP = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")
barm = WB[:, [i for i, n in enumerate(bn) if n.startswith(ARMP)]].sum(1)
AX = {}
for s, sg in (("l", 1), ("r", -1)):
    AX[s] = np.array(G.bone_w(arm, "upperarm_" + s)) + np.array((-sg * 0.025, 0.0, -0.075))
zone = {}
for k in ("blouse", "cardigan"):
    V0 = objs[k][0]
    zone[k] = {s: np.where(np.linalg.norm(V0 - AX[s], axis=1) < 0.08)[0] for s in "lr"}
R["poke"] = {}; R["armpit_test2"] = {}
for pose in ("rest", "test", "test2"):
    G.set_named_pose(arm, pose)
    PB, PT = G.arrays(ob["body"], posed=True); tr = G.bvh(PB, PT)
    for k in ("blouse", "cardigan", "trousers"):
        PV = G.arrays(ob[k], posed=True)[0]
        d = np.full(len(PV), np.nan); part = np.zeros(len(PV), bool)
        for i, p in enumerate(PV):
            loc, n, fi, dd = tr.find_nearest(Vector(p), 0.06)
            if loc is None:
                continue
            sgn = (np.array(p) - np.array(loc[:])) @ np.array(n[:])
            d[i] = dd if sgn >= 0 else -dd
            part[i] = barm[PT[fi]].mean() > 0.5
        ok = ~np.isnan(d) & (d > -0.03)              # < -3 cm = neck-boundary / far-side artifacts
        r = {}
        for nm, m in (("trunk_legs", ok & ~part), ("arm_hand", ok & part)):
            r[nm] = {"poke": int((d[m] < 0).sum()), "min_cm": round(float(d[m].min()) * 100, 2) if m.any() else None}
        R["poke"]["%s_%s" % (pose, k)] = r
        if pose == "test2" and k in zone:
            R["armpit_test2"][k] = {s: {"min_cm": round(float(np.nanmin(d[zone[k][s]])) * 100, 2),
                                        "p5_cm": round(float(np.nanpercentile(d[zone[k][s]], 5)) * 100, 2),
                                        "n_lt_0p8": int((d[zone[k][s]] < 0.008).sum()), "n": int(len(zone[k][s]))} if len(zone[k][s]) else {"n": 0} for s in "lr"}
    # cardigan over blouse (posed)
    BL = G.arrays(ob["blouse"], posed=True); tb = G.bvh(*BL)
    CV = G.arrays(ob["cardigan"], posed=True)[0]
    H = (CV[:, 2] - SOLE) * 100
    sel = np.where((H > 84) & (H < 126))[0]
    dc, _, _ = G.signed_dist(tb, CV[sel], 0.03)
    dc = dc[~np.isnan(dc) & (dc > -0.03)]
    R["poke"]["%s_card_over_blouse" % pose] = {"neg": int((dc < 0).sum()), "lt_0p2": int((dc < 0.002).sum()), "min_cm": round(float(dc.min()) * 100, 2)}
G.C.reset_pose(arm)
# back-panel roughness (rest): Laplacian residual of the outer layer on the back, h 84-128
o = ob["cardigan"]; V = objs["cardigan"][0]; nb = G.neighbours(o)
H = (V[:, 2] - SOLE) * 100
bk = np.where((H > 84) & (H < 128) & (V[:, 1] > 0.02))[0]
lr = G.lap_rough(V, nb)[bk] * 1000
R["back_rough_mm"] = {"p50": round(float(np.median(lr)), 3), "p99": round(float(np.percentile(lr, 99)), 3), "max": round(float(lr.max()), 3)}
json.dump(R, open(a[1], "w"), indent=1, default=float)
print("G16M", json.dumps({"poke": R["poke"], "armpit": R["armpit_test2"], "rough": R["back_rough_mm"]}))
