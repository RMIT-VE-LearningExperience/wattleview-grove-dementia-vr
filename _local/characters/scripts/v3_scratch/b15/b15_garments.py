# B15 optional: garment clearance vs the bare body at the B15 levels. Read-only import, no save, no export.
import bpy, json
import numpy as np
P = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
src = open(P + "scripts/v3_scratch/b15/b15_measure.py").read().split("\n")
cut = next(i for i, l in enumerate(src) if l.startswith("# ---------- landmarks"))
exec("\n".join(src[:cut]))  # imports body+face and defines slicing helpers
N = json.load(open(P + "scripts/v3_scratch/b15/b15_numbers.json"))
G = {}
for tag, f in [("trousers", "garments/v13/export/MariaElder_Trousers_v13.fbx"),
               ("blouse", "garments/v14/export/MariaElder_Blouse_v14.fbx"),
               ("cardigan", "garments/v14/export/MariaElder_Cardigan_v14.fbx")]:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=P + f)
    ms = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
    Vs, Ts, off = [], [], 0
    for o in ms:
        V, T = mesh_arrays(o); Vs.append(V); Ts.append(T + off); off += len(V)
    G[tag] = (np.vstack(Vs), np.vstack(Ts))
    print("B15G", tag, [o.name for o in ms], len(G[tag][0]))
out = {}
for lv in ("bust", "underbust", "waist", "waist_at_0.60H", "abdomen", "hip_buttock"):
    z = SOLE + N[lv]["z_h"] / 100.0
    q = torso_ref(z); b = hslice(z, q)
    row = {"body_per": round(b["per"], 1), "body_hull": round(b["hull"], 1), "body_depth": round(b["depth"], 1)}
    for tag, (V, T) in G.items():
        L = hslice(z, q, V, T)
        if L:
            row[tag] = {"per": round(L["per"], 1), "hull": round(L["hull"], 1), "front_y_minus_body": round(cm(L["P3"][:, 1].min() - b["P3"][:, 1].min()), 2),
                        "depth": round(L["depth"], 1), "width": round(L["width"], 1)}
    out[lv] = row
ua, la, hd = bone("upperarm_l"), bone("lowerarm_l"), bone("hand_l")
th, ca, ft = bone("thigh_l"), bone("calf_l"), bone("foot_l")
def axis_pt(a, b, z):
    t = (z - a[2]) / (b[2] - a[2]); return a + t * (b - a)
limbs = {"mid_upper_arm": (ua, la), "forearm_max": (la, hd), "mid_thigh": (th, ca), "knee": (th, ca), "calf_max": (ca, ft)}
for lv, (a, b) in limbs.items():
    z = SOLE + N[lv]["z_h"] / 100.0; q = axis_pt(a, b, z); n = b - a
    bl = loop_at(BV, BT, q, n, q); row = {"body_per": round(bl["per"], 1) if bl else None}
    for tag, (V, T) in G.items():
        L = loop_at(V, T, q, n, q)
        if L: row[tag] = {"per": round(L["per"], 1), "hull": round(L["hull"], 1)}
    out[lv] = row
json.dump(out, open(P + "scripts/v3_scratch/b15/b15_garment_clearance.json", "w"), indent=1)
print("B15GJSON", json.dumps(out))
