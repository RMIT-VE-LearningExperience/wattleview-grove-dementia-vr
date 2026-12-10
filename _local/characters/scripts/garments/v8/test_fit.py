import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v8common as C, v8shape as S
import numpy as np
arm, body = C.load_body(C.args().get("body", C.DEFAULT_BODY))
F = S.make_fit(body, arm)
L = S.measure(F, arm)
for k in ("acro_l", "neckpt_l", "deltoid_w"):
    v = L[k]; print("L", k, [round(c * 100, 1) for c in v] if hasattr(v, "__len__") else round(v * 100, 2))
ob = C.new_obj("Fit", F.P, F.tris)
ob.data.materials.append(C.flat_mat("Skin", C.COL["body"]))
body.hide_render = True
out = os.path.join(C.OUT, "look"); C.setup_render("WORKBENCH", 800)
for v in ("front", "left", "back", "tq"):
    C.shoot(os.path.join(out, "fit_neck_%s.png" % v), v, (0, 0, 1.12), 0.45, 800, 1.0)
