# G17 diag: v14 vs v16 cardigan rest diff on the front; posed (test2) renders with hard key front-left.
# args after --: <blend> <abs out_prefix> [render 0/1]
import bpy, sys, math, json
import numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g17")
import g17lib as G
C = G.C
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
pre = a[1]
arm = bpy.data.objects["root"]
o = bpy.data.objects["Cardigan"]
V = np.array([v.co[:] for v in o.data.vertices])
np.save(pre + "_restV.npy", V)
print("G17DIAG nverts", len(V), "mats", [m.name if m else None for m in o.data.materials],
      "objs", [(x.name, x.type) for x in bpy.data.objects])
G.set_named_pose(arm, "test2")
bpy.context.view_layer.update()
PV, T = G.arrays(o, posed=True)
np.save(pre + "_test2V.npy", PV)
if len(a) > 2 and a[2] == "1":
    keep = {"Body": "body", "Blouse": "blouse", "Cardigan": "cardigan", "Trousers": "trousers"}
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            if ob.name in keep:
                ob.hide_render = False; ob.color = C.srgb(C.COL[keep[ob.name]])
            else:
                ob.hide_render = True
    C.setup_render("WORKBENCH", 1000, 1.0)
    sc = bpy.context.scene; sh = sc.display.shading
    sc.display.render_aa = '8'
    sh.color_type = 'OBJECT'; sh.light = 'STUDIO'; sh.show_cavity = False
    sh.use_world_space_lighting = True; sh.studiolight_rotate_z = math.radians(-40)
    sh.show_shadows = True; sh.shadow_intensity = 0.5
    sc.display.light_direction = (-0.45, -0.55, 0.70)
    SOLE = -0.05525
    C.shoot(pre + "_q3.png", -35, (0.02, 0, SOLE + 1.03), 0.50, 1000, 1.0)
    C.shoot(pre + "_front.png", 0, (0, 0, SOLE + 1.03), 0.62, 1000, 1.0)
    C.shoot(pre + "_left.png", 90, (0, 0, SOLE + 1.03), 0.62, 1000, 1.0)
print("G17DIAG DONE")
