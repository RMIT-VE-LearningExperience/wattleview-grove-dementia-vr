# G15 proof renders: args after --: <blend> <out_prefix>   (WORKBENCH, flat object colours, ortho)
import bpy, sys, math
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g15")
import g15lib as G
C = G.C
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
pre = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/" + a[1]   # absolute (a relative path resolved to C:\ before)
arm = bpy.data.objects["root"]
keep = {"Body": "body", "Blouse": "blouse", "Cardigan": "cardigan", "Trousers": "trousers"}
for o in bpy.data.objects:
    if o.type == 'MESH':
        if o.name in keep:
            o.hide_viewport = False; o.hide_render = False; o.hide_set(False)
            c = C.srgb(C.COL[keep[o.name]]); o.color = c
        else:
            o.hide_render = True
C.setup_render("WORKBENCH", 1400, 0.5)
sh = bpy.context.scene.display.shading
sh.color_type = 'OBJECT'; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'WORLD'
sh.cavity_ridge_factor = 0.0; sh.cavity_valley_factor = 1.0
bpy.context.scene.display.render_aa = '8'
SOLE = min((o.matrix_world @ v.co).z for v in bpy.data.objects["Body"].data.vertices[::50]) if False else -0.05525
for pose in ("rest", "test"):
    if pose == "rest":
        C.reset_pose(arm)
    else:
        G.test_pose(arm)
    bpy.context.view_layer.update()
    for v in ("front", "left", "back"):
        C.shoot(f"{pre}_{pose}_{v}.png", v, (0, 0, SOLE + 0.80), 1.85, 1400, 0.5)
    # close-ups: torso side + three-quarter, legs back + left
    C.shoot(f"{pre}_{pose}_torso_left.png", "left", (0, 0, SOLE + 1.08), 0.55, 1000, 1.0)
    C.shoot(f"{pre}_{pose}_torso_tq.png", "tq", (0, 0, SOLE + 1.08), 0.62, 1000, 1.0)
    C.shoot(f"{pre}_{pose}_legs_back.png", "back", (0, 0, SOLE + 0.48), 1.0, 1000, 1.0)
    C.shoot(f"{pre}_{pose}_legs_left.png", "left", (0, 0, SOLE + 0.48), 1.0, 1000, 1.0)
print("G15 RENDER DONE")
