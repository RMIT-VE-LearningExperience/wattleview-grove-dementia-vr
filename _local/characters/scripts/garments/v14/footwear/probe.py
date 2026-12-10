import bpy, os, sys, json
import numpy as np
from mathutils import Vector
CHAR = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters"
bpy.ops.wm.open_mainfile(filepath=os.path.join(CHAR, "garments", "v13", "v13_final.blend"))
for o in bpy.data.objects:
    print("OBJ", o.name, o.type, tuple(round(s, 4) for s in o.scale), o.parent.name if o.parent else None,
          len(o.data.vertices) if o.type == 'MESH' else '', [m.type for m in o.modifiers],
          [m.name for m in o.data.materials] if o.type == 'MESH' else '', len(o.vertex_groups) if o.type == 'MESH' else '')
arm = bpy.data.objects["root"]
print("bones", len(arm.data.bones), arm.matrix_world)
for n in ("foot_l", "ball_l", "foot_r", "ball_r", "calf_l", "calf_twist_01_l", "calf_twist_02_l", "pelvis"):
    b = arm.data.bones.get(n)
    if b: print("BONE", n, [round(c * 100, 3) for c in b.head_local], [round(c * 100, 3) for c in b.tail_local], b.parent.name if b.parent else None)
print([b.name for b in arm.data.bones if any(k in b.name for k in ("calf", "foot", "ball", "ankle", "toe", "bigtoe", "littletoe", "index_", "middle_", "ring_", "pinky_")) and not b.name.endswith(("_l_", )) and ("_l" in b.name)][:80])
body = bpy.data.objects["Body"]
X = np.array([v.co[:] for v in body.data.vertices])
print("body z min", X[:, 2].min() * 100, "max", X[:, 2].max() * 100)
for s, sg in (("l", 1), ("r", -1)):
    m = (X[:, 2] < 0.16) & (np.sign(X[:, 0]) == sg)
    P = X[m]
    print(s, "foot verts", m.sum(), "x", P[:, 0].min() * 100, P[:, 0].max() * 100, "y", P[:, 1].min() * 100, P[:, 1].max() * 100, "z", P[:, 2].min() * 100)
    # groups used by the low leg verts
    idx = np.nonzero(m)[0]
    gs = {}
    for i in idx:
        for g in body.data.vertices[i].groups:
            if g.weight > 0.01:
                nm = body.vertex_groups[g.group].name; gs[nm] = gs.get(nm, 0) + 1
    print(s, "groups", sorted(gs.items(), key=lambda t: -t[1]))
tr = bpy.data.objects["Trousers"]
T = np.array([v.co[:] for v in tr.data.vertices])
for sg in (1, -1):
    P = T[np.sign(T[:, 0]) == sg]
    lo = P[P[:, 2] < P[:, 2].min() + 0.03]
    print("trouser hem side", sg, "zmin", P[:, 2].min() * 100, "hem pts z range", lo[:, 2].min() * 100, lo[:, 2].max() * 100,
          "x", lo[:, 0].min() * 100, lo[:, 0].max() * 100, "y", lo[:, 1].min() * 100, lo[:, 1].max() * 100)
print("trouser groups", [g.name for g in tr.vertex_groups][:60])
print("scene", bpy.context.scene.render.engine, [w.name for w in bpy.data.worlds])
for m in bpy.data.materials: print("MAT", m.name)
