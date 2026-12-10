import bpy, json, numpy as np
P = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
def info(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path)
    o = [o for o in bpy.data.objects if o.type == 'MESH'][0]; am = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    uv = o.data.uv_layers[0].data
    W = [tuple((g.group, round(g.weight, 5)) for g in v.groups) for v in o.data.vertices]
    return {"verts": len(o.data.vertices), "polys": len(o.data.polygons), "polyverts": [tuple(p.vertices) for p in o.data.polygons].__hash__ if False else sum(hash(tuple(p.vertices)) for p in o.data.polygons),
            "slots": [m.name if m else None for m in o.data.materials], "groups": [g.name for g in o.vertex_groups],
            "uvsum": round(sum(d.uv[0] * 1.3 + d.uv[1] for d in uv), 3), "bones": [b.name for b in am[0].data.bones],
            "weights": hash(tuple(W)), "scales": [list(o.scale), list(am[0].scale)]}
a = info(P + "export/garments/v16/MariaElder_Blouse_v16.fbx"); b = info(P + "export/garments/v19b/MariaElder_Blouse_v19.fbx")
R = {k: a[k] == b[k] for k in a}; R["verts"] = b["verts"]; R["nbones"] = len(b["bones"])
print("FBXCHK", json.dumps(R))
