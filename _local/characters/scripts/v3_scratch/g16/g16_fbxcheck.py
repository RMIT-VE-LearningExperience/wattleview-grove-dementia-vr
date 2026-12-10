# G16: re-import each v16 FBX into an empty scene; compare counts, slots, groups, UVs, bones with the v15 FBX.
import bpy, json
P = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
R = {}


def info(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    ms = [o for o in bpy.data.objects if o.type == 'MESH']
    am = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    o = ms[0]
    uv = o.data.uv_layers[0].data
    return {"verts": len(o.data.vertices), "polys": len(o.data.polygons), "slots": [m.name if m else None for m in o.data.materials],
            "groups": [g.name for g in o.vertex_groups], "uv": [u.name for u in o.data.uv_layers],
            "uvsum": round(sum(d.uv[0] * 1.3 + d.uv[1] for d in uv), 3), "polyverts": sum(len(p.vertices) for p in o.data.polygons),
            "bones": [b.name for b in am[0].data.bones] if am else [],
            "mesh_scale": [round(x, 4) for x in o.scale], "arm_scale": [round(x, 4) for x in am[0].scale] if am else None}


for k in ("Blouse", "Cardigan", "Trousers"):
    new = info(P + "export/garments/v16/MariaElder_%s_v16.fbx" % k)
    old = info(P + "export/garments/v15/MariaElder_%s_v15.fbx" % k)
    same = {f: new[f] == old[f] for f in ("verts", "polys", "polyverts", "slots", "groups", "uv", "uvsum", "bones", "mesh_scale", "arm_scale")}
    R[k] = {"v16": {f: new[f] for f in ("verts", "polys", "mesh_scale", "arm_scale")}, "nbones": len(new["bones"]), "same": same}
json.dump(R, open(P + "scripts/v3_scratch/g16/fbxcheck.json", "w"), indent=1)
print("G16FBX", json.dumps(R))
