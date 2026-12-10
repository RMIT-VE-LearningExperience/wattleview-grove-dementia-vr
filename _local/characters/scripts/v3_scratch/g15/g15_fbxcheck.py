# G15: re-import each v15 FBX into an empty scene; compare verts, slots, groups, UVs, bbox with the v14/v13 sources.
import bpy, json, sys
P = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
SRC = {"Blouse": P + "garments/v14/export/MariaElder_Blouse_v14.fbx", "Cardigan": P + "garments/v14/export/MariaElder_Cardigan_v14.fbx",
       "Trousers": P + "garments/v13/export/MariaElder_Trousers_v13.fbx"}
R = {}


def info(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    ms = [o for o in bpy.data.objects if o.type == 'MESH']
    am = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    o = ms[0]
    bb = [o.matrix_world @ v.co for v in o.data.vertices]
    return {"verts": len(o.data.vertices), "polys": len(o.data.polygons), "slots": [m.name if m else None for m in o.data.materials],
            "groups": len(o.vertex_groups), "uv": [u.name for u in o.data.uv_layers], "bones": len(am[0].data.bones) if am else 0,
            "mesh_scale": [round(x, 4) for x in o.scale], "arm_scale": [round(x, 4) for x in am[0].scale] if am else None,
            "zmin_m": round(min(p.z for p in bb), 4), "zmax_m": round(max(p.z for p in bb), 4)}


for k, sp in SRC.items():
    new = info(P + "export/garments/v15/MariaElder_%s_v15.fbx" % k)
    old = info(sp)
    same = {f: new[f] == old[f] for f in ("verts", "polys", "slots", "groups", "uv", "bones")}
    R[k] = {"v15": new, "old": old, "same": same}
json.dump(R, open(P + "scripts/v3_scratch/g15/fbxcheck.json", "w"), indent=1)
print("G15FBX", json.dumps({k: v["same"] for k, v in R.items()}))
print("G15FBX2", json.dumps({k: [v["v15"]["mesh_scale"], v["v15"]["arm_scale"], v["v15"]["verts"]] for k, v in R.items()}))
