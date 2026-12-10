import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
fit = bpy.data.objects["FitBody"]
names = [g.name for g in fit.vertex_groups]
isarm = np.array([any(k in n.lower() for k in ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")) for n in names])
baw = np.zeros(len(fit.data.vertices))
for v in fit.data.vertices:
    for g in v.groups:
        if isarm[g.group]:
            baw[v.index] += g.weight
for pose in ("rest", "armsdown", "narrow"):
    C.set_pose(arm, pose)
    bco, btri = C.world_mesh(fit)
    ta = baw[btri].mean(1) > 0.5
    trunk = C.bvh_np(bco, btri[~ta]); armt = C.bvh_np(bco, btri[ta])
    av = baw > 0.5
    d1 = C.signed_dist(trunk, bco[av], 0.05)
    d2 = C.signed_dist(armt, bco[~av], 0.05)
    g = C.signed_dist(trunk, bco[av], 0.10)
    print(pose, "arm skin inside trunk", int(np.nansum(d1 < 0)), "min cm", round(float(np.nanmin(d1)) * 100, 2) if np.any(~np.isnan(d1)) else None,
          "| trunk skin inside arm", int(np.nansum(d2 < 0)), "| arm verts within 0.6 cm of trunk", int(np.nansum(g < 0.006)))
