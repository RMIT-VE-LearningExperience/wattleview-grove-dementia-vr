import bpy, json, numpy as np
P = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
bpy.ops.wm.open_mainfile(filepath=P + "export/garments/v17/v17_work.blend")
arm = bpy.data.objects["root"]
print("PROBE objs", [(o.name, o.type, o.parent.name if o.parent else None, [round(x, 4) for x in o.matrix_world.to_translation()], [round(x, 4) for x in o.matrix_world.to_euler()], [round(x,4) for x in o.scale]) for o in bpy.data.objects])
r = {b["name"]: b for b in json.load(open(P + "export/garments/v17/ue_refpose.json"))["bones"]}
A, B = [], []
for b in arm.data.bones:
    if b.name in r:
        h = arm.matrix_world @ b.matrix_local.translation
        A.append(list(h)); B.append(r[b.name]["loc"])
A = np.array(A); B = np.array(B)
X = np.c_[A, np.ones(len(A))]
M, res, *_ = np.linalg.lstsq(X, B, rcond=None)
print("PROBE nmatch", len(A), "fit\n", np.round(M.T, 4), "resid max", np.abs(X @ M - B).max())
for n in ("pelvis", "head", "hand_l", "spine_03"):
    b = arm.data.bones[n]; print("PROBE", n, np.round(np.array(arm.matrix_world @ b.matrix_local.translation) * 100, 3), np.round(r[n]["loc"], 3))
for k in ("Body", "Blouse", "Cardigan"):
    o = bpy.data.objects.get(k)
    if o: print("PROBE mods", k, [(m.type, getattr(m, "object", None) and m.object.name) for m in o.modifiers], len(o.data.vertices), len(o.vertex_groups))
