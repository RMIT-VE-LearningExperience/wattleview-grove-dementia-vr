import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g17")
import g17lib as G
EX = G.P + "export/garments/"; SC = G.P + "scripts/v3_scratch/g17/"
sel = np.where(np.load(SC + "v18_sel.npy"))[0] if np.load(SC + "v18_sel.npy").dtype == bool else np.load(SC + "v18_sel.npy")
out = {}
for t in ("v17", "v18"):
    bpy.ops.wm.open_mainfile(filepath=EX + "%s/%s_work.blend" % (t, t))
    arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
    G.set_named_pose(arm, "test2"); bpy.context.view_layer.update()
    CV, _ = G.arrays(o, posed=True)
    tr = G.bvh(*G.arrays(bpy.data.objects["Body"], posed=True))
    d, _, _ = G.signed_dist(tr, CV[sel], 0.05)
    out[t] = (CV[sel], d)
(A, da), (Bv, db) = out["v17"], out["v18"]
new = ~np.isnan(db) & (db < 0) & ~(~np.isnan(da) & (da < 0))
D = (Bv - A) * 100
print("DIAG n_newpoke", int(new.sum()), "move cm mean", np.round(D[new].mean(0), 2), "max", round(float(np.linalg.norm(D[new], axis=1).max()), 2))
print("DIAG d17 of new", np.round(np.nanpercentile(da[new] * 100, [0, 50, 100]), 2), "d18", np.round(np.nanpercentile(db[new] * 100, [0, 50, 100]), 2))
print("DIAG pos (x,y,z cm) med", np.round(np.median(Bv[new], 0) * 100, 1), "zrange", np.round(np.percentile(Bv[new, 2] * 100, [5, 95]), 1))
