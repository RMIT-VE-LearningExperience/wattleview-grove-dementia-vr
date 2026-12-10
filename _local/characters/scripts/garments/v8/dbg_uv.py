import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
C.reset_pose(arm)
ob = bpy.data.objects["Maria_Cardigan_v8"]
me = ob.data
uv = me.uv_layers.active.data
armw = np.array(ob["armw"])
ra = me.attributes.get("rim")
rim = [d.value for d in ra.data] if ra is not None else [0] * len(me.polygons)
rows = []
for p in me.polygons:
    if p.material_index != 0 or rim[p.index]:
        continue
    li = list(p.loop_indices)
    P = [me.vertices[me.loops[i].vertex_index].co for i in li[:3]]
    U = [uv[i].uv for i in li[:3]]
    e1, e2 = P[1] - P[0], P[2] - P[0]
    if e1.cross(e2).length < 1e-10:
        continue
    x = e1.normalized(); y = e1.cross(e2).cross(e1).normalized()
    M3 = np.array([[e1.dot(x), e2.dot(x)], [e1.dot(y), e2.dot(y)]])
    M2 = np.array([[U[1].x - U[0].x, U[2].x - U[0].x], [U[1].y - U[0].y, U[2].y - U[0].y]])
    try:
        J = M2 @ np.linalg.inv(M3)
    except np.linalg.LinAlgError:
        continue
    s = np.linalg.svd(J, compute_uv=False)
    if s[1] <= 1e-3 * s[0]:
        continue
    c = p.center
    a = np.mean([armw[v] for v in p.vertices])
    # 3D quad shape: aspect of the face itself (squashed faces from the drape)
    ed = [(me.vertices[p.vertices[i]].co - me.vertices[p.vertices[(i + 1) % p.loop_total]].co).length for i in range(p.loop_total)]
    rows.append((s[0] / s[1] - 1, c.x, c.y, c.z, a, max(ed) / max(min(ed), 1e-6), p.loop_total))
R = np.array(rows)
print("faces", len(R), "p95 aniso", np.percentile(R[:, 0], 95))
for name, m in (("sleeve", R[:, 4] > 0.5), ("trunk", R[:, 4] <= 0.5)):
    print(name, "n", m.sum(), "p50 %.2f p95 %.2f" % tuple(np.percentile(R[m, 0], [50, 95])))
bad = R[R[:, 0] > 1.0]
print("bad >100%:", len(bad))
for lo, hi in ((-1, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 1.05), (1.05, 1.2), (1.2, 2)):
    m = (bad[:, 3] >= lo) & (bad[:, 3] < hi)
    print(" z %.2f-%.2f: %d  sleeve %d  edge-aspect p50 %.1f" % (lo, hi, m.sum(), (bad[m, 4] > 0.5).sum(),
                                                              np.median(bad[m, 5]) if m.any() else 0))
print("3D edge aspect p95 all %.2f, of bad %.2f" % (np.percentile(R[:, 5], 95), np.percentile(bad[:, 5], 50) if len(bad) else 0))
print("tri share of bad", (bad[:, 6] == 3).mean() if len(bad) else 0)
