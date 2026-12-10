import bpy, sys, numpy as np
p = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=p)
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    print("OBJ", o.name, o.type, "hide_render", o.hide_render, "mods", [(m.type, getattr(m,'object',None) and m.object.name) for m in o.modifiers] if o.type=='MESH' else "")
arm = bpy.data.objects.get("root")
if arm: print("pose_position", arm.data.pose_position, [ (b.name, tuple(round(x,3) for x in b.rotation_quaternion)) for b in arm.pose.bones if b.rotation_quaternion[0] < 0.999][:10])
for k in ("Trousers","Blouse","Cardigan"):
    o = bpy.data.objects[k]; e = o.evaluated_get(dg); m = e.to_mesh()
    X = np.array([v.co for v in m.vertices]); X0 = np.array([v.co for v in o.data.vertices])
    E = np.array([ed.vertices[:] for ed in m.edges])
    L = np.linalg.norm(X[E[:,0]]-X[E[:,1]], axis=1)
    L0 = np.linalg.norm(X0[E[:,0]]-X0[E[:,1]], axis=1) if len(X0)==len(X) else None
    bad = np.nonzero(L > 0.06)[0]
    wsum = np.zeros(len(o.data.vertices))
    for v in o.data.vertices: wsum[v.index] = sum(g.weight for g in v.groups)
    print(k, "nv", len(X), "long edges", len(bad), "max", L.max(), "rest max", None if L0 is None else L0.max(), "zero-w verts", int((wsum<1e-4).sum()))
    if len(bad):
        vs = np.unique(E[bad].ravel())
        print("  bad vert sample rest", X0[vs[:6]].round(3).tolist(), "wsum", wsum[vs[:12]].round(2).tolist())
        print("  groups of first bad", [(o.vertex_groups[g.group].name, round(g.weight,2)) for g in o.data.vertices[int(vs[0])].groups])
    e.to_mesh_clear()
