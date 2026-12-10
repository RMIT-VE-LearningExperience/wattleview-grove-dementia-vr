# G16 proof renders: args after --: <blend> <abs out_prefix>   (WORKBENCH, flat object colours, ortho, G15 cameras)
# back views also with a raking light (world-space studio light + shadow from high on her side) to show ridges / steps.
import bpy, sys, math
import numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
C = G.C
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
pre = a[1]
only = a[2].split(",") if len(a) > 2 else None
arm = bpy.data.objects["root"]
keep = {"Body": "body", "Blouse": "blouse", "Cardigan": "cardigan", "Trousers": "trousers"}
for o in bpy.data.objects:
    if o.type == 'MESH':
        if o.name in keep:
            o.hide_viewport = False; o.hide_render = False; o.hide_set(False)
            o.color = C.srgb(C.COL[keep[o.name]])
        else:
            o.hide_render = True
C.setup_render("WORKBENCH", 1400, 0.5)
sc = bpy.context.scene
sh = sc.display.shading
bpy.context.scene.display.render_aa = '8'
SOLE = -0.05525


def flat():
    sh.color_type = 'OBJECT'; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'WORLD'
    sh.cavity_ridge_factor = 0.0; sh.cavity_valley_factor = 1.0
    sh.use_world_space_lighting = False; sh.show_shadows = False


def rake(side=1.0):
    """light from high above and to one side of her back: grazing across the back panel."""
    flat()
    sh.show_cavity = False
    sh.use_world_space_lighting = True; sh.studiolight_rotate_z = math.radians(180.0 + 70.0 * side)
    sh.show_shadows = True; sh.shadow_intensity = 0.6
    sc.display.light_direction = (0.55 * side, 0.35, 0.76)


AXR = {}
for s, sg in (("l", 1), ("r", -1)):
    AXR[s] = (s, sg)
for pose in ("rest", "test", "test2"):
    if only and pose not in only:
        continue
    G.set_named_pose(arm, pose)
    bpy.context.view_layer.update()
    flat()
    for v in ("front", "left", "back"):
        C.shoot(f"{pre}_{pose}_{v}.png", v, (0, 0, SOLE + 0.80), 1.85, 1400, 0.5)
    C.shoot(f"{pre}_{pose}_torso_left.png", "left", (0, 0, SOLE + 1.08), 0.55, 1000, 1.0)
    C.shoot(f"{pre}_{pose}_torso_tq.png", "tq", (0, 0, SOLE + 1.08), 0.62, 1000, 1.0)
    C.shoot(f"{pre}_{pose}_legs_back.png", "back", (0, 0, SOLE + 0.48), 1.0, 1000, 1.0)
    C.shoot(f"{pre}_{pose}_legs_left.png", "left", (0, 0, SOLE + 0.48), 1.0, 1000, 1.0)
    C.shoot(f"{pre}_{pose}_torso_back.png", "back", (0, 0, SOLE + 1.08), 0.62, 1000, 1.0)
    rake(1.0)
    C.shoot(f"{pre}_{pose}_torso_back_rake.png", "back", (0, 0, SOLE + 1.08), 0.62, 1000, 1.0)
    C.shoot(f"{pre}_{pose}_legs_back_rake.png", "back", (0, 0, SOLE + 0.48), 1.0, 1000, 1.0)
    flat()
    if pose == "test2":
        for s, sg in (("l", 1), ("r", -1)):
            c = G.bone_posed(arm, "upperarm_" + s) + np.array((-sg * 0.02, 0.0, -0.07))
            C.shoot(f"{pre}_{pose}_pit_{s}_side.png", 90 if s == "l" else 270, tuple(c), 0.30, 1000, 1.0)
            C.shoot(f"{pre}_{pose}_pit_{s}_back.png", 150 if s == "l" else 210, tuple(c), 0.30, 1000, 1.0)
            C.shoot(f"{pre}_{pose}_pit_{s}_front.png", 30 if s == "l" else 330, tuple(c), 0.30, 1000, 1.0)
    C.reset_pose(arm)
print("G16 RENDER DONE")
