import bpy, sys, bmesh, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g23")
import g23lib as L
bpy.ops.wm.open_mainfile(filepath=L.P + "export/garments/v16/v16_work.blend")
print("OBJS", [(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else 0) for o in bpy.data.objects])
arm = bpy.data.objects["root"]; bl = bpy.data.objects["Blouse"]
V = L.coords(bl); n = len(V)
bm = bmesh.new(); bm.from_mesh(bl.data); bm.verts.ensure_lookup_table()
lab = -np.ones(n, int); k = 0
for v in bm.verts:
    if lab[v.index] >= 0: continue
    st = [v]; lab[v.index] = k
    while st:
        a = st.pop()
        for e in a.link_edges:
            o = e.other_vert(a)
            if lab[o.index] < 0: lab[o.index] = k; st.append(o)
    k += 1
mi = np.zeros(n, int)
for p in bl.data.polygons:
    for vi in p.vertices: mi[vi] = p.material_index
c = np.array(arm.data.bones["neck_01"].head_local)
print("neck01", c, "mats", [m.name for m in bl.data.materials])
for i in range(k):
    s = lab == i
    if s.sum() < 30: continue
    print("ISL", i, s.sum(), "mat", np.bincount(mi[s]).tolist(), "z %.3f..%.3f" % (V[s, 2].min() - c[2], V[s, 2].max() - c[2]),
          "x %.3f..%.3f" % (V[s, 0].min(), V[s, 0].max()), "y %.3f..%.3f" % (V[s, 1].min(), V[s, 1].max()))
print("nislands", k, "small", int((np.bincount(lab) < 30).sum()))
# boundary verts of the main collar island
np.save(L.P + "scripts/v3_scratch/g23/lab.npy", lab); np.save(L.P + "scripts/v3_scratch/g23/mi.npy", mi)
