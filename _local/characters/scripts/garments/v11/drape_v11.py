"""v11 stage 1 (copy of v10; --tr_kind proc = procedural trousers, gen11.py). v10 stage 1: fit body + foundation proxy + three ease envelopes, draped trousers -> blouse -> cardigan.
blender -b --factory-startup -P drape_v10.py -- --body <MariaElder_body.fbx> [--frames 90] [--edge 0.009]
Writes garments/v10/v10_drape.blend and drape_log.json.
Changes vs v9: two-leg trousers with a crotch seam and a foot-aware hem; blouse simulated against body+proxy only
(tucked under the trouser waistband); cardigan envelope built without the blouse points (no batwing web)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import v8common as C
C.OUT = os.path.join(C.CHAR, "garments", "v11")
C.EXP = os.path.join(C.CHAR, "garments", "v11", "export")
import v8shape as S
import v8garm as G
import v9lib as V
import gen9 as N
import gen10 as T
import gen11 as P11
from v8common import log

A = C.args()
BODY = A.get("body", C.DEFAULT_BODY)
FR = int(A.get("frames", 90))
EDGE = float(A.get("edge", 0.009))
ONLY = str(A.get("only", "trousers,blouse,cardigan")).split(",")
OUT = C.OUT
LOOK = os.path.join(OUT, "renders"); os.makedirs(LOOK, exist_ok=True)
LOG = {"body": BODY, "frames": FR, "edge_m": EDGE}

arm, body = C.load_body(BODY)
F = S.make_fit(body, arm)
L = S.measure(F, arm)
LOG["neck_measured"] = {k: (list(v) if hasattr(v, "__len__") else v) for k, v in T.measure_neck(F).items()}
D = G.design(F, L)
D["cardigan_neck_air"] = float(A.get("car_neck_air", 0.022))   # cardigan neckline sits out on the shoulders,
LOG["cardigan_neck_air_cm"] = D["cardigan_neck_air"] * 100     # so its rib band shows below the blouse collar
LOG["landmarks_cm"] = {k: round(float(v) * 100, 1) for k, v in L.items() if isinstance(v, float)}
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


def finish_env(ob, edge):
    V.voxel_union(ob, 0.004, 4)
    V.quadify(ob, edge)
    return ob


def prep(ob, name, col):
    ob.name = ob.data.name = name
    ob.data.materials.append(C.flat_mat("M_" + name.lower(), C.COL[col]))
    for p in ob.data.polygons:
        p.use_smooth = True


done = {}
t0 = time.time()
if "trousers" in ONLY and A.get("tr_kind", "") == "proc":
    tr, info = P11.trousers_proc(F, L, D, A)
    LOG["trouser_env"] = info
    finish_env(tr, EDGE * float(A.get("tr_edge_k", 1.1)))
    LOG["trouser_open_loops"] = P11.cut_trousers(tr, D)
    if float(A.get("crease", 1)) > 0:
        P11.crease(tr, D, L)
    prep(tr, "Trousers", "trousers")
    LOG["tr_hem_z_cm"] = round(D["tr_hem_z"] * 100, 2)
    done["tr"] = tr
elif "trousers" in ONLY:
    tr, info = T.trouser_envelope(F, L, D, proxies)
    LOG["trouser_env"] = info
    finish_env(tr, EDGE * 1.1)
    LOG["trouser_open_loops"] = T.cut_trousers(tr, F, L, D)
    prep(tr, "Trousers", "trousers")
    dw = N.bnd_dist(tr, lambda c: c.z > D["tr_waist_z"] - 0.01)
    dh = N.bnd_dist(tr, lambda c: c.z < L["floor"] + 0.2)
    pin = np.maximum(np.clip(1.0 - dw / 0.04, 0, 1), float(A.get("hem_pin", 0.8)) * np.clip(1.0 - dh / 0.04, 0, 1))
    LOG["trousers"] = V.simulate(tr, [fit] + proxies, pin, A.get("tr_kind", "trousers2"),
                                 frames=int(A.get("tr_frames", 60)), pin_stiff=float(A.get("pin_stiff", 6.0)),
                                 quality=int(A.get("tr_quality", 10)))
    done["tr"] = tr
if "blouse" in ONLY:
    bl = N.blouse_envelope(F, L, D, proxies, under_pts=None)
    finish_env(bl, EDGE)
    hem_b = L["waist_z"] - 0.045
    T.cut_blouse(bl, F, L, D, hem_b)
    LOG["blouse_hem_z_cm"] = round(hem_b * 100, 1)
    prep(bl, "Blouse", "blouse")
    dn = N.bnd_dist(bl, lambda c: c.z > L["armpit_z"] + 0.05)
    pin = np.clip(1.0 - dn / 0.025, 0, 1)
    LOG["blouse"] = V.simulate(bl, [fit] + proxies, pin, "blouse", frames=FR, quality=int(A.get("bl_quality", 10)))
    done["bl"] = bl
if "cardigan" in ONLY:
    car, SL = N.cardigan_envelope(F, L, D, proxies, under_pts=None)
    finish_env(car, EDGE)
    N.cut_cardigan(car, F, L, D)
    prep(car, "Cardigan", "cardigan")
    hem = D["hem_z"]
    dn = N.bnd_dist(car, lambda c: c.z > L["armpit_z"] + 0.05)
    dh = N.bnd_dist(car, lambda c: c.z < hem + 0.01 and abs(c.x) < 0.3 and not near_wr(c))
    dc = N.bnd_dist(car, lambda c: near_wr(c))
    pin = np.clip(1.0 - dn / 0.025, 0, 1)
    shr = np.maximum((dh < 0.04).astype(float), (dc < 0.05).astype(float))
    cols = [fit] + proxies + ([done["tr"]] if "tr" in done else [])
    LOG["cardigan"] = V.simulate(car, cols, pin, "knit", frames=FR, shrink=shr,
                                 shrink_max=float(A.get("rib_shrink", 0.12)), dist=float(A.get("car_dist", 0.006)))
    done["car"] = car
LOG["seconds"] = round(time.time() - t0, 1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "v11_drape%s.blend" % A.get("tag", "")))
json.dump(LOG, open(os.path.join(OUT, "drape_log%s.json" % A.get("tag", "")), "w"), indent=1, default=str)
C.setup_render("WORKBENCH", 900, 1.0)
for v in ("front", "left", "tq", "back"):
    C.shoot(os.path.join(LOOK, "drape%s_%s.png" % (A.get("tag", ""), v)), v, (0, 0, 0.62), 1.45, 900, 0.5)
log("done")
