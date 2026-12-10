import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import v8common as C, v8shape as S, v8garm as G, v9lib as V
from v8shape import ARM
arm, body = C.load_body(C.DEFAULT_BODY)
F = S.make_fit(body, arm); L = S.measure(F, arm)
pr = V.foundation_proxy(F, L)
P = V.collision_points(F, pr)
for k,o in enumerate(pr):
    Q = np.array([v.co[:] for v in o.data.vertices]); print("proxy", k, Q.min(0)*100, Q.max(0)*100)
nonarm = F.lab != ARM
for z in np.arange(0.73, 0.86, 0.01):
    m = nonarm & (np.abs(F.P[:,2]-z)<0.004)
    print("z %.0f body x %.1f..%.1f" % (z*100, F.P[m,0].min()*100, F.P[m,0].max()*100))
ob = bpy.data.objects.get("FitBody")
