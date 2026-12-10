import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
C.reset_pose(arm)
ob = bpy.data.objects["Maria_Cardigan_v8"]
armw = np.array(ob["armw"])
bm = bmesh.new(); bm.from_mesh(ob.data)
uvl = bm.loops.layers.uv.active
sl = [e for e in bm.edges if e.seam and all(armw[v.index] > 0.5 and v.co.x > 0.15 for v in e.verts)]
par = {}
def f(a):
    while par.setdefault(a, a) != a:
        a = par[a]
    return a
for e in sl:
    a, b = e.verts[0].index, e.verts[1].index
    par[f(a)] = f(b)
comp = {}
for e in sl:
    for v in e.verts:
        comp.setdefault(f(v.index), []).append(v.co.copy())
print("left sleeve seam edges", len(sl), "components", len(comp))
for k, pts in sorted(comp.items(), key=lambda kv: -len(kv[1]))[:8]:
    P = np.array([p[:] for p in pts])
    print("  comp n %d  x %.1f..%.1f z %.1f..%.1f y %.1f..%.1f" % (len(P), P[:, 0].min() * 100, P[:, 0].max() * 100,
          P[:, 2].min() * 100, P[:, 2].max() * 100, P[:, 1].min() * 100, P[:, 1].max() * 100))
# worst faces: show their location and the UV size vs 3D size
bad = []
for fc in bm.faces:
    if fc.material_index != 0 or len(fc.verts) < 3:
        continue
    c = fc.calc_center_median()
    if not (c.x > 0.15 and np.mean([armw[v.index] for v in fc.verts]) > 0.5):
        continue
    l = fc.loops
    e1 = l[1].vert.co - l[0].vert.co; e2 = l[2].vert.co - l[0].vert.co
    u1 = l[1][uvl].uv - l[0][uvl].uv; u2 = l[2][uvl].uv - l[0][uvl].uv
    x = e1.normalized(); y = e1.cross(e2).cross(e1).normalized()
    M3 = np.array([[e1.dot(x), e2.dot(x)], [e1.dot(y), e2.dot(y)]]); M2 = np.array([[u1.x, u2.x], [u1.y, u2.y]])
    try:
        s = np.linalg.svd(M2 @ np.linalg.inv(M3), compute_uv=False)
    except np.linalg.LinAlgError:
        continue
    if s[1] > 0 and s[0] / s[1] > 2.0:
        bad.append((c.x, c.y, c.z))
B = np.array(bad)
print("left sleeve faces aniso>100%:", len(B))
if len(B):
    H, ex = np.histogram(B[:, 2], bins=8)
    print(" z hist", list(zip(np.round(ex[:-1] * 100, 1).tolist(), H.tolist())))
    print(" y split front/back", int((B[:, 1] < 0).sum()), int((B[:, 1] >= 0).sum()))
