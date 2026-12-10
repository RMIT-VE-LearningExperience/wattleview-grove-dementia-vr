import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
cg = bpy.data.objects["Maria_Cardigan_v8"]; tr = bpy.data.objects["Maria_Trousers_v8"]
C.set_pose(arm, "rest")
co, tri = C.world_mesh(cg); tco, _ = C.world_mesh(tr)
armw = np.array(cg["armw"])
keep = armw[tri].mean(1) <= 0.5
tree = C.bvh_np(co, tri[keep])
pts = tco[tco[:, 2] > 0.756 + 0.005]
d = C.signed_dist(tree, pts, 0.04)
bad = pts[~np.isnan(d) & (d > 0)]
print("POKE", len(bad))
if len(bad):
    print("x", np.round(np.percentile(bad[:, 0], [0, 50, 100]) * 100, 1), "y", np.round(np.percentile(bad[:, 1], [0, 50, 100]) * 100, 1),
          "z", np.round(np.percentile(bad[:, 2], [0, 50, 100]) * 100, 1))
    print("sample", np.round(bad[::max(1, len(bad) // 12)] * 100, 1).tolist())
# cardigan hem levels
lo = co[armw <= 0.5]
print("cardigan trunk z min", round(lo[:, 2].min() * 100, 1))
for x in (-0.15, -0.08, 0.0, 0.08, 0.15):
    for side in (-1, 1):
        m = (np.abs(lo[:, 0] - x) < 0.01) & (np.sign(lo[:, 1]) == side)
        if m.any():
            print("hem at x %.0f %s: z %.1f" % (x * 100, "front" if side < 0 else "back", lo[m, 2].min() * 100))
