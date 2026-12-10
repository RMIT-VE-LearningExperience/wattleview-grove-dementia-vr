# G20 renders: v16 | v19 in the true UE pose; proof sheet (Blender v16 | editor crop).
import bpy, sys, os, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g20")
import g20lib as L
OUT = L.P + "clips/g20_garments/"
TMP = OUT + "tmp/"; os.makedirs(TMP, exist_ok=True)
arm, O, D = L.setup()
V19 = np.load(L.G20 + "v19_blouse_rest.npy")
for o in bpy.data.objects:
    o.hide_render = True
L.render_setup(900)
CACHE = {}


def scene(fr, which):
    for o in [o for o in bpy.data.objects if o.name.startswith("P_")]:
        bpy.data.objects.remove(o)
    X = L.pose_all(D, fr, blouseV=(V19 if which == 19 else None))
    for t in ("body", "face", "blouse", "card"):
        ob = L.static_copy(O[t], "P_" + t, X[t]); ob.color = L.COLS[t] + (1,); ob.hide_render = False
    S = L.skin_mats(fr); b = arm.data.bones["neck_01"]
    return S["neck_01"][:3, :3] @ np.array(b.head_local) + S["neck_01"][:3, 3]


SHOTS = {"g20_cmp_f240_close": (240, 28, 14, 0.55, 0.02), "g20_cmp_f150_front": (150, 0, 6, 0.75, -0.02),
         "g20_cmp_f150_q3": (150, -35, 8, 0.75, -0.02), "g20_cmp_f0_q3": (0, -35, 8, 0.75, -0.02),
         "g20_cmp_back": (150, 180, 12, 0.75, 0.0)}
only = sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else list(SHOTS) + ["proof"]
for nm in [s for s in only if s in SHOTS]:
    fr, az, el, dist, dz = SHOTS[nm]
    px = []
    for which in (16, 19):
        cc = scene(fr, which)
        p = TMP + "%s_v%d.png" % (nm, which)
        L.shoot(p, cc + np.array([0, 0, dz]), az, el, dist, 85); px.append(L.load_px(p))
    L.sbs(px, OUT + nm + ".png", 900)
if "proof" in only:
    cc = scene(240, 16)
    p = TMP + "proof_v16.png"; L.shoot(p, cc + np.array([0, 0, 0.02]), 28, 14, 0.55, 85)
    ed = L.load_px(L.P + "clips/clip_v5/frames/f_0240.png")
    H = ed.shape[0]
    crop = ed[H - 1080 + 0:H - 600, 650:1450]  # pixel rows are bottom-up in Blender images
    L.sbs([crop, L.load_px(p)], OUT + "g20_proof_pose.png", 900)
print("RENDER DONE")
