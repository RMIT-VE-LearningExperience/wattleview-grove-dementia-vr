import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g20")
import g20lib as L
bpy.ops.wm.open_mainfile(filepath=L.P + "export/garments/v16/v16_work.blend")
arm = bpy.data.objects["root"]; bl = bpy.data.objects["Blouse"]
V = L.coords(bl)
print("MATS", [m.name if m else None for m in bl.data.materials], "groups", len(bl.vertex_groups), "uv", [u.name for u in bl.data.uv_layers])
import bmesh
bm = bmesh.new(); bm.from_mesh(bl.data)
# islands
lab = -np.ones(len(V), int); k = 0
for v in bm.verts:
    if lab[v.index] >= 0: continue
    st = [v]; lab[v.index] = k
    while st:
        a = st.pop()
        for e in a.link_edges:
            o = e.other_vert(a)
            if lab[o.index] < 0: lab[o.index] = k; st.append(o)
    k += 1
for i in range(k):
    s = lab == i
    print("ISL", i, s.sum(), "z %.3f-%.3f x %.3f-%.3f y %.3f-%.3f" % (V[s,2].min(), V[s,2].max(), V[s,0].min(), V[s,0].max(), V[s,1].min(), V[s,1].max()))
mi = np.zeros(len(V), int)
for p in bl.data.polygons:
    for vi in p.vertices: mi[vi] = p.material_index
for m in range(len(bl.data.materials)):
    s = mi == m; 
    if s.any(): print("MAT", m, s.sum(), "z %.3f-%.3f" % (V[s,2].min(), V[s,2].max()))
for n in ("neck_01", "neck_02", "head", "spine_05", "clavicle_l"):
    print("BONE", n, np.array(arm.data.bones[n].head_local).round(4))
c = np.array(arm.data.bones["neck_01"].head_local)
th = np.degrees(np.arctan2(V[:, 0] - c[0], -(V[:, 1] - c[1])))
r = np.hypot(V[:, 0] - c[0], V[:, 1] - c[1])
for z in np.arange(c[2] - 0.14, c[2] + 0.08, 0.01):
    s = (np.abs(V[:, 2] - z) < 0.005) & (r < 0.14)
    if s.sum() < 3: continue
    L_ = th[s & (th > 0)]; R_ = th[s & (th < 0)]
    print("Z %+.0fcm n %d  minth L %.1f R %.1f  r %.1f-%.1f cm  yfront %.3f" % ((z - c[2]) * 100, s.sum(), L_.min() if len(L_) else 999, -R_.max() if len(R_) else 999, r[s].min()*100, r[s].max()*100, V[s,1].min()))
# weights top bones for verts above neck01-3cm
W = L.weights(bl)
from collections import Counter
cn = Counter()
for i in np.nonzero(V[:, 2] > c[2] - 0.03)[0]:
    for n, w in W[i]: cn[n] += w
print("WTS", cn.most_common(10))
np.save(L.G20 + "v16_blouse_rest.npy", V)
