import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g20")
import g20lib as L
OUT = L.P + "clips/g20_garments/"
arm, O, D = L.setup()
for o in bpy.data.objects:
    o.hide_render = True
fr = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else 240
X = L.pose_all(D, fr)
objs = []
for t in ("body", "face", "blouse", "card"):
    ob = L.static_copy(O[t], "P_" + t, X[t]); ob.color = {"body": (0,1,0,1), "face": (0.2,0.3,1,1)}.get(t, L.COLS[t] + (1,)); ob.hide_render = False; objs.append(ob)
# neck base centre: posed neck_01 head
S = L.skin_mats(fr); b = arm.data.bones["neck_01"]; h = np.array(b.head_local)
c = S["neck_01"][:3, :3] @ h + S["neck_01"][:3, 3]
print("NECK01 posed", c)
L.render_setup(900)
for az, el in ((28, 14),):
    L.shoot(OUT + "tmp_diagI_az%d.png" % az, c + np.array([0, 0, 0.02]), az, el, 0.8, 85)
print("PROOF DONE")
