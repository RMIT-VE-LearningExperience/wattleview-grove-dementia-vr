"""import the Face FBX (UE export) as post_v13 does and compare it to the R3N vertex dump (face_pts.npy)."""
import bpy, sys, os
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
OUT = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/garments/v13"
FACE = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/export/MariaElder_R3N_face.fbx"
src = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=src)
arm = bpy.data.objects["root"]
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=FACE, use_anim=False)
new = [o for o in bpy.data.objects if o not in before]
for o in new:
    print("OBJ", o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else "", tuple(round(s, 4) for s in o.scale), o.parent.name if o.parent else None,
          [m.name for m in o.data.materials] if o.type == 'MESH' else "", len(o.vertex_groups) if o.type == 'MESH' else "")
fm = max([o for o in new if o.type == 'MESH'], key=lambda o: len(o.data.vertices))
P = np.array([fm.matrix_world @ v.co for v in fm.data.vertices])
print("range", P.min(0), P.max(0))
F = np.load(os.path.join(OUT, "face_pts.npy"))
kd = KDTree(len(F))
for i, p in enumerate(F): kd.insert(Vector(p), i)
kd.balance()
e = np.array([kd.find(Vector(p))[2] for p in P[::7]])
print("nearest to dump mean/max", e.mean(), e.max(), "n fbx", len(P), "n dump", len(F))
farm = next((o for o in new if o.type == 'ARMATURE'), None)
if farm:
    for bn in ("neck_01", "neck_02", "head"):
        if bn in farm.data.bones:
            print("BONE", bn, farm.matrix_world @ farm.data.bones[bn].head_local, arm.matrix_world @ arm.data.bones[bn].head_local)
