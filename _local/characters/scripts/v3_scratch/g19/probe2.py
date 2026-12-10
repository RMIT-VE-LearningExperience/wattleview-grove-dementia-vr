import bpy, sys, numpy as np
from mathutils import Vector
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g19")
import g17lib as G, g19lib as L
bpy.ops.wm.open_mainfile(filepath=G.P + "export/garments/v17/v17_work.blend")
arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
L.set_ue_pose(arm, 150)
w = np.load(SC + "g17/v17_w.npy")
CV, CT = G.arrays(o, posed=True)
for k in ("Blouse", "Body"):
    ob = bpy.data.objects[k]
    BV, BT = G.arrays(ob, posed=True)
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me = e.to_mesh()
    me.calc_loop_triangles()
    TN = np.array([t.normal[:] for t in me.loop_triangles]); TC = np.array([t.center[:] for t in me.loop_triangles]); e.to_mesh_clear()
    fr = (TC[:, 1] < -0.06) & (np.abs(TC[:, 0]) < 0.15) & (TC[:, 2] > 0.85) & (TC[:, 2] < 1.1)
    print("P2", k, "front tris", int(fr.sum()), "normal y>0 frac", float((TN[fr, 1] > 0).mean()))
    tr = G.bvh(BV, BT)
    idx = np.where(w > 0)[0]
    d, n, near = G.signed_dist(tr, CV[idx], 0.03)
    neg = idx[~np.isnan(d) & (d < 0)]
    # ray toward front (-y) and toward back (+y)
    fwd = sum(1 for i in neg if tr.ray_cast(Vector(CV[i]), Vector((0, -1, 0)), 0.03)[0] is not None)
    bwd = sum(1 for i in neg if tr.ray_cast(Vector(CV[i]), Vector((0, 1, 0)), 0.05)[0] is not None)
    print("P2", k, "neg", len(neg), "surface in front", fwd, "surface behind", bwd)
    H = (CV[neg, 2] + 0.05525) * 100
    print("P2", k, "neg h hist", np.histogram(H, bins=[80, 90, 95, 100, 105, 110, 115, 130])[0].tolist(), "absx>10cm", int((np.abs(CV[neg, 0]) > 0.10).sum()))
