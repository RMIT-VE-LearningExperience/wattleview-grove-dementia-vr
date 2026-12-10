# G18: re-import the v18 cardigan FBX into an empty scene; compare counts, slots, groups, UVs, bones with the v16 FBX.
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
            "W": {g.name: {v.index: round(gg.weight, 4) for v in o.data.vertices for gg in v.groups if gg.group == g.index} for g in o.vertex_groups},
            "Y": [v.co[1] for v in o.data.vertices], "Z": [v.co[2] for v in o.data.vertices],
            "mesh_scale": [round(x, 4) for x in o.scale], "arm_scale": [round(x, 4) for x in am[0].scale] if am else None}


for k in ("Cardigan",):
    new = info(P + "export/garments/v18/MariaElder_%s_v18.fbx" % k)
    old = info(P + "export/garments/v16/MariaElder_%s_v16.fbx" % k)
    same = {f: new[f] == old[f] for f in ("verts", "polys", "polyverts", "slots", "groups", "uv", "uvsum", "bones", "mesh_scale", "arm_scale")}
    import numpy as np
    nV = new["verts"]; names = sorted(set(new["W"]) | set(old["W"]))
    dW = np.zeros(nV)
    for g in names:
        a = np.zeros(nV); b = np.zeros(nV)
        for i, x in new["W"].get(g, {}).items(): a[i] = x
        for i, x in old["W"].get(g, {}).items(): b[i] = x
        dW = np.maximum(dW, np.abs(a - b))
    fm = np.load(P + "scripts/v3_scratch/g17/v18_free.npy"); fm = fm if fm.dtype == bool else np.isin(np.arange(nV), fm)
    Y = np.array(new["Y"]); ch = dW > 0.002
    wd = {"n_changed": int(ch.sum()), "n_changed_back_half": int((ch & (Y > np.median(Y))).sum()), "n_changed_front_half": int((ch & (Y <= np.median(Y))).sum()), "max_dw": round(float(dW.max()), 3), "n_changed_outside_v18_front_mask": int((ch & ~fm).sum())}
    R[k] = {"weights_vs_v16": wd, "v18": {f: new[f] for f in ("verts", "polys", "mesh_scale", "arm_scale")}, "nbones": len(new["bones"]), "same": same}
json.dump(R, open(P + "scripts/v3_scratch/g17/fbxcheck18.json", "w"), indent=1)
print("G18FBX", json.dumps(R))
