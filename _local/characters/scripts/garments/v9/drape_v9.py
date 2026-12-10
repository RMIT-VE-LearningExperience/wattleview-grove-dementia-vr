"""v9 stage 1: collision body + foundation proxy + three ease envelopes, draped in order trousers -> blouse -> cardigan.
blender -b --factory-startup -P drape_v9.py -- --body <MariaElder_body.fbx> [--frames 80] [--edge 0.009]
Writes garments/v9/v9_drape.blend (objects Trousers, Blouse, Cardigan, FoundationProxy0/1) and drape_log.json."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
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
FR = int(A.get("frames", 80))
EDGE = float(A.get("edge", 0.009))
ONLY = str(A.get("only", "trousers,blouse,cardigan")).split(",")
OUT = C.OUT
LOOK = os.path.join(OUT, "renders"); os.makedirs(LOOK, exist_ok=True)
LOG = {"body": BODY, "frames": FR, "edge_m": EDGE}

arm, body = C.load_body(BODY)
F = S.make_fit(body, arm)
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
wr = {s: V.arm_chain(L, s)[2] for s in "lr"}
near_wr = lambda c, r=0.1: min((c - wr["l"]).length, (c - wr["r"]).length) < r


def finish_env(ob, name, col, edge):
    V.voxel_union(ob, 0.004, 4)
    V.quadify(ob, edge)
    return ob


def prep(ob, name, col):
    ob.name = ob.data.name = name
    ob.data.materials.append(C.flat_mat("M_" + name.lower(), C.COL[col]))
    for p in ob.data.polygons:
        p.use_smooth = True


def pts(obs):
    return np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in obs]) if obs else None


done = []
t0 = time.time()
if "trousers" in ONLY:
    tr = N.trouser_envelope(F, L, D, proxies)
    finish_env(tr, "Trousers", "trousers", EDGE * 1.1)
    N.cut_trousers(tr, F, L, D)
    prep(tr, "Trousers", "trousers")
    dw = N.bnd_dist(tr, lambda c: c.z > D["tr_waist_z"] - 0.01)
    pin = np.clip(1.0 - dw / 0.03, 0, 1)
    LOG["trousers"] = V.simulate(tr, [fit] + proxies, pin, "trousers", frames=FR)
    done.append(tr)
if "blouse" in ONLY:
    bl = N.blouse_envelope(F, L, D, proxies, under_pts=pts(done))
    finish_env(bl, "Blouse", "blouse", EDGE)
    N.cut_blouse(bl, F, L, D)
    prep(bl, "Blouse", "blouse")
    dn = N.bnd_dist(bl, lambda c: c.z > L["armpit_z"] + 0.05)
    pin = np.clip(1.0 - dn / 0.025, 0, 1)
    LOG["blouse"] = V.simulate(bl, [fit] + proxies + done, pin, "blouse", frames=FR)
    done.append(bl)
if "cardigan" in ONLY:
    car, SL = N.cardigan_envelope(F, L, D, proxies, under_pts=pts(done))
    finish_env(car, "Cardigan", "cardigan", EDGE)
    N.cut_cardigan(car, F, L, D)
    prep(car, "Cardigan", "cardigan")
    hem = D["hem_z"]
    dn = N.bnd_dist(car, lambda c: c.z > L["armpit_z"] + 0.05)
    dh = N.bnd_dist(car, lambda c: c.z < hem + 0.01 and abs(c.x) < 0.3 and not near_wr(c))
    dc = N.bnd_dist(car, lambda c: near_wr(c))
    pin = np.clip(1.0 - dn / 0.025, 0, 1)
    shr = np.maximum((dh < 0.04).astype(float), (dc < 0.05).astype(float))
    LOG["cardigan"] = V.simulate(car, [fit] + proxies + done, pin, "knit", frames=FR,
                                 shrink=shr, shrink_max=float(A.get("rib_shrink", 0.12)))
    done.append(car)
LOG["seconds"] = round(time.time() - t0, 1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "v9_drape.blend"))
json.dump(LOG, open(os.path.join(OUT, "drape_log.json"), "w"), indent=1)
C.setup_render("WORKBENCH", 900, 1.0)
for v in ("front", "left", "tq", "back"):
    C.shoot(os.path.join(LOOK, "drape_%s.png" % v), v, (0, 0, 0.62), 1.45, 900, 0.5)
log("done")
