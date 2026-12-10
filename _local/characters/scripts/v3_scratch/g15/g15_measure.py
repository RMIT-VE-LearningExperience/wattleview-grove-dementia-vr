# G15 measure: python args after --: <blend> <out.json> [posed 0/1]
import bpy, sys, json, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g15")
import g15lib as G
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
arm = bpy.data.objects["root"]
G.C.reset_pose(arm)
N = json.load(open(G.P + "scripts/v3_scratch/b15/b15_numbers.json"))
ob = {k: bpy.data.objects[n] for k, n in (("body", "Body"), ("blouse", "Blouse"), ("cardigan", "Cardigan"), ("trousers", "Trousers"))}
for o in ob.values():
    o.hide_viewport = False; o.hide_set(False)
bpy.context.view_layer.update()
objs = {k: G.arrays(o) for k, o in ob.items()}
SOLE = objs["body"][0][:, 2].min()
print("G15 SOLE", SOLE)
G.init_slicing(*objs["body"])
R = {"rest": G.measure_rest(arm, objs, SOLE, N), "rest_clear": G.clearance(objs)}
R["rest_extra"] = G.extra_measures(arm, objs, SOLE, N)
side = np.sign(objs["trousers"][0][:, 0])
info = G.test_pose(arm)
objp = {k: G.arrays(o, posed=True) for k, o in ob.items()}
objp["trousers_side"] = side
R["pose_info"] = info
R["pose"] = G.posed_checks(objp, SOLE, N)
R["pose_back_line"] = G.back_line(objp, SOLE)
R["pose_body_moved_cm"] = round(float(np.abs(objp["body"][0] - objs["body"][0]).max()) * 100, 1)
json.dump(R, open(a[1], "w"), indent=1)
print("G15JSON", json.dumps(R))
