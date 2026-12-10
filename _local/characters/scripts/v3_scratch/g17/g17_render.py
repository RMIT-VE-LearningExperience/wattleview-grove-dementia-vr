# G17 renders: args after -- : <blend> <abs prefix> <poses comma> ; poses: test2, flexm4, flexp4, rest
import bpy, sys, math
import numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g17")
import g17lib as G
C = G.C
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); pre = a[1]; poses = a[2].split(",")
views = a[3].split(",") if len(a) > 3 else ["front", "q3", "left", "right", "rake", "back"]
arm = bpy.data.objects["root"]
keep = {"Body": "body", "Blouse": "blouse", "Cardigan": "cardigan", "Trousers": "trousers"}
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        if ob.name in keep:
            ob.hide_render = False; ob.color = C.srgb(C.COL[keep[ob.name]])
        else:
            ob.hide_render = True
C.setup_render("WORKBENCH", 1000, 1.0)
sc = bpy.context.scene; sh = sc.display.shading; sc.display.render_aa = '8'
sh.color_type = 'OBJECT'; sh.light = 'STUDIO'; sh.show_cavity = False
SOLE = -0.05525


def key(rot, ld):
    sh.use_world_space_lighting = True; sh.studiolight_rotate_z = math.radians(rot)
    sh.show_shadows = True; sh.shadow_intensity = 0.5; sc.display.light_direction = ld


for pose in poses:
    if pose == "test2" or pose.startswith("flex"):
        G.set_named_pose(arm, "test2")
        if pose != "test2":
            dd = (-1.0 if pose[4] == "m" else 1.0) * float(pose[5:])
            for n, f in (("spine_03", 10 / 30), ("spine_04", 12 / 30), ("spine_05", 8 / 30)):
                G.rot_bone_world(arm, n, (1, 0, 0), dd * f)
    else:
        C.reset_pose(arm)
    bpy.context.view_layer.update()
    c = (0, 0, SOLE + 1.03)
    for v in views:
        if v == "front":
            key(-40, (-0.45, -0.55, 0.70)); C.shoot(f"{pre}_{pose}_front.png", 0, c, 0.62, 1000, 1.0)
        if v == "q3":
            key(-40, (-0.45, -0.55, 0.70)); C.shoot(f"{pre}_{pose}_q3.png", -35, (0.02, 0, SOLE + 1.03), 0.50, 1000, 1.0)
        if v == "left":
            key(-40, (-0.45, -0.55, 0.70)); C.shoot(f"{pre}_{pose}_left.png", 90, c, 0.62, 1000, 1.0)
        if v == "right":
            key(40, (0.45, -0.55, 0.70)); C.shoot(f"{pre}_{pose}_right.png", -90, c, 0.62, 1000, 1.0)
        if v == "rake":
            key(0, (0.0, -0.25, 0.97)); C.shoot(f"{pre}_{pose}_rake.png", 0, c, 0.62, 1000, 1.0)
        if v == "back":
            key(180, (0.45, 0.55, 0.70)); C.shoot(f"{pre}_{pose}_back.png", 180, c, 0.62, 1000, 1.0)
print("G17 RENDER DONE")
