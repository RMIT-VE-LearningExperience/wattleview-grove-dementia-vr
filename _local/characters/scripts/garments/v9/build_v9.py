"""v9 garments entry script (cloth drape).
blender -b --factory-startup -P build_v9.py -- --body <MariaElder_body.fbx> [--stage all|env|sim|finish] [--frames 90]
Stage env: fit body + foundation proxy + ease envelopes (quads, cuts). Stage sim: cloth drape trousers -> blouse ->
cardigan, each against the frozen layers below. Stage finish: ribs, band, buttons, collar, rims, UVs, skin, checks,
renders, contact sheet, numbers, export (only with --export)."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
import v8common as C
C.OUT = os.path.join(C.CHAR, "garments", "v9")
C.EXP = os.path.join(C.CHAR, "export", "garments", "v9")
import v8shape as S
import v8garm as G
import v9lib as V
import gen9 as N
from v8common import log

A = C.args()
BODY = A.get("body", C.DEFAULT_BODY)
STAGE = A.get("stage", "env")
OUT = C.OUT
os.makedirs(OUT, exist_ok=True)
LOOK = os.path.join(OUT, "renders"); os.makedirs(LOOK, exist_ok=True)
NUM = {}

arm, body = C.load_body(BODY)
F = S.make_fit(body, arm)
F.N = S.vertex_normals(F.P, F.tris)
L = S.measure(F, arm)
D = G.design(F, L)
fit = C.new_obj("FitBody", F.P, F.tris)
for p in fit.data.polygons:
    p.use_smooth = True
fit.data.materials.append(C.flat_mat("Skin", C.COL["body"]))
body.hide_render = True; body.hide_viewport = True
proxies = V.foundation_proxy(F, L)
for p in proxies:
    p.hide_render = True

t = time.time()
car, SL = N.cardigan_envelope(F, L, D, proxies)
V.voxel_union(car, 0.004, 4)
V.quadify(car, float(A.get("edge", 0.008)))
N.cut_cardigan(car, F, L, D)
car.data.materials.append(C.flat_mat("M_cardigan", C.COL["cardigan"]))
for p in car.data.polygons:
    p.use_smooth = True
log("cardigan env built %.1fs" % (time.time() - t))
C.setup_render("WORKBENCH", 900, 0.5)


def looks(tag):
    for v in ("front", "left", "tq", "back"):
        C.shoot(os.path.join(LOOK, "%s_%s.png" % (tag, v)), v, (0, 0, 0.95), 0.75, 900, 1.0)


if STAGE == "env":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "v9_env.blend"))
    looks("env")
    for pr in proxies:
        pr.hide_render = False
    car.hide_render = True
    C.shoot(os.path.join(LOOK, "env_proxy_tq.png"), "tq", (0, 0, 0.95), 0.75, 900, 1.0)
    log("done"); sys.exit(0)

# ----------------------------------------------------------------------------- cardigan drape
hem = D["hem_z"]
wr = {s: V.arm_chain(L, s)[2] for s in "lr"}
dn = N.bnd_dist(car, lambda c: c.z > L["armpit_z"] + 0.05)
dh = N.bnd_dist(car, lambda c: c.z < hem + 0.01 and abs(c.x) < 0.3 and min((c - wr["l"]).length, (c - wr["r"]).length) > 0.1)
dc = N.bnd_dist(car, lambda c: min((c - wr["l"]).length, (c - wr["r"]).length) < 0.1)
pin = np.clip(1.0 - dn / 0.025, 0, 1)
shr = np.maximum((dh < 0.04).astype(float), (dc < 0.05).astype(float))
car["rib"] = [int(i) for i in np.nonzero(shr > 0)[0]]
NUM["cardigan_sim"] = V.simulate(car, [fit] + proxies, pin, "knit", frames=int(A.get("frames", 90)),
                                 shrink=shr, shrink_max=float(A.get("rib_shrink", 0.12)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "v9_sim.blend"))
looks("sim")
json.dump(NUM, open(os.path.join(OUT, "sim_log.json"), "w"), indent=1)
log("done")
