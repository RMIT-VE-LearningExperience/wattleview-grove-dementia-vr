import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
fit = bpy.data.objects["FitBody"]; ob = bpy.data.objects["Maria_Cardigan_v8"]
for pose in ("rest", "armsdown"):
    C.set_pose(arm, pose)
    bco, btri = C.world_mesh(fit); co, tri = C.world_mesh(ob)
    tree = C.bvh_np(bco, btri)
    sd = C.signed_dist(tree, co, 0.3)
    armw = np.array(ob["armw"])
    # body vertex arm weight via vertex groups
    names = [g.name for g in fit.vertex_groups]
    isarm = np.array([any(k in n.lower() for k in ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")) for n in names])
    baw = np.zeros(len(fit.data.vertices))
    for v in fit.data.vertices:
        for g in v.groups:
            if isarm[g.group]:
                baw[v.index] += g.weight
    from mathutils import Vector
    bad = np.nonzero(sd < 0.002)[0]
    near_arm = 0; rows = []
    for i in bad:
        loc, n, fi, d = tree.find_nearest(Vector(co[i]), 0.3)
        t = btri[fi]; w = baw[t].mean()
        near_arm += w > 0.5
        rows.append((armw[i] > 0.5, w > 0.5))
    rows = np.array(rows) if rows else np.zeros((0, 2), bool)
    print(pose, "bad", len(bad), "cloth sleeve / nearest skin arm:",
          "S-A", int((rows[:, 0] & rows[:, 1]).sum()), "S-T", int((rows[:, 0] & ~rows[:, 1]).sum()),
          "T-A", int((~rows[:, 0] & rows[:, 1]).sum()), "T-T", int((~rows[:, 0] & ~rows[:, 1]).sum()))
    tt = bad[(~rows[:, 0]) & (~rows[:, 1])] if len(bad) else bad
    if len(tt):
        print("  T-T sample cm", np.round(co[tt[:8]] * 100, 1).tolist(), "sd", np.round(sd[tt[:8]] * 100, 2).tolist())
        print("  T-T x range", round(co[tt, 0].min() * 100, 1), round(co[tt, 0].max() * 100, 1), "z", round(co[tt, 2].min() * 100, 1), round(co[tt, 2].max() * 100, 1))
