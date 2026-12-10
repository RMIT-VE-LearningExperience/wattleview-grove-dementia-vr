# G23 renders: v16 | v20 in the true UE pose, body + face + cardigan v17 + trousers visible.
import bpy, sys, os, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g23")
import g23lib as L
OUT = L.P + "clips/g23_garments/"
TMP = OUT + "tmp/"; os.makedirs(TMP, exist_ok=True)
arm, O, D = L.setup()
D["trou"] = dict(V=L.coords(O["trou"]), W=L.weights(O["trou"]), T=L.tris(O["trou"]))
V20 = np.load(L.G23 + "v20_blouse_rest.npy")
for o in bpy.data.objects:
    o.hide_render = True
L.render_setup(900)
TAGS = ("body", "face", "blouse", "card", "trou")


def scene(fr, which):
    for o in [o for o in bpy.data.objects if o.name.startswith("P_")]:
        bpy.data.objects.remove(o)
    X = L.pose_all(D, fr, tags=TAGS, blouseV=(V20 if which == 20 else None))
    for t in TAGS:
        ob = L.static_copy(O[t], "P_" + t, X[t]); ob.color = L.COLS[t] + (1,); ob.hide_render = False
    S = L.skin_mats(fr); b = arm.data.bones["neck_01"]
    return S["neck_01"][:3, :3] @ np.array(b.head_local) + S["neck_01"][:3, 3]


SHOTS = {"g23_cmp_f240_close": (240, 0, 10, 0.55, -0.03), "g23_cmp_f240_close_q3": (240, -35, 10, 0.55, -0.03),
         "g23_cmp_f150_front": (150, 0, 6, 0.75, -0.05), "g23_cmp_f150_q3": (150, -35, 8, 0.75, -0.05),
         "g23_cmp_f0_q3": (0, -35, 8, 0.75, -0.05), "g23_cmp_back": (150, 180, 12, 0.75, -0.02)}
only = sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else list(SHOTS) + ["macro"]
for nm in [s for s in only if s in SHOTS]:
    fr, az, el, dist, dz = SHOTS[nm]
    px = []
    for which in (16, 20):
        cc = scene(fr, which)
        p = TMP + "%s_v%d.png" % (nm, which)
        L.shoot(p, cc + np.array([0, 0, dz]), az, el, dist, 85); px.append(L.load_px(p))
    L.sbs(px, OUT + nm + ".png", 900)
if "macro" in only:
    cc = scene(240, 20); px = []
    for az in (-50, 0, 50):
        p = TMP + "macro_%d.png" % az; L.shoot(p, cc + np.array([0, 0, -0.035]), az, 12, 0.32, 85); px.append(L.load_px(p))
    L.sbs(px, OUT + "g23_collar_macro.png", 900)
print("RENDER DONE")
