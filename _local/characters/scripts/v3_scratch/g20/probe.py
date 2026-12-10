import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g20")
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g19")
import g20lib as L, g19lib
bpy.ops.wm.open_mainfile(filepath=L.P + "export/garments/v16/v16_work.blend")
print("OBJS", [(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else 0, [m.type for m in o.modifiers]) for o in bpy.data.objects])
arm = bpy.data.objects["root"]
print("ARM mw", np.array(arm.matrix_world).round(4).tolist())
with bpy.data.libraries.load(L.P + "export/garments/v17/v17_work.blend") as (src, dst):
    dst.objects = ["Cardigan"]
c17 = dst.objects[0]; c17.name = "Cardigan17"; bpy.context.scene.collection.objects.link(c17)
print("C17", len(c17.data.vertices), c17.parent, [m.object.name if m.type == 'ARMATURE' else m.type for m in c17.modifiers])
face, FV, FW, FT, K, dif = L.import_face(arm)
print("FACE verts", len(FV), "Kdif", dif, "z range", FV[:, 2].min(), FV[:, 2].max())
S = g19lib.set_ue_pose(arm, 150)
h = arm.matrix_world @ arm.pose.bones["head"].head
print("HEAD UE", h.x * 100, -h.y * 100, h.z * 100)
S2 = L.skin_mats(150)
for nm in ("Blouse", "Body", "Cardigan17"):
    o = bpy.data.objects[nm]
    V = L.coords(o); X, Wm, names = L.lbs(V, L.weights(o), S2)
    dg = bpy.context.evaluated_depsgraph_get(); m = o.evaluated_get(dg).to_mesh()
    E = np.array([v.co[:] for v in m.vertices]); M = np.array(o.matrix_world); E = E @ M[:3, :3].T + M[:3, 3]
    print("LBS", nm, len(V), "err cm", np.abs(E - X).max() * 100)
# face neck bones in face weights
from collections import Counter
cnt = Counter(n for r in FW for n, w in r)
print("FACE bones", cnt.most_common(12))
print("missing", [n for n in cnt if n not in S2])
