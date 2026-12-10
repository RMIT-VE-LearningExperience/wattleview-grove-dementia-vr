import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
cd = bpy.data.objects["Maria_Cardigan_v8"]
co = np.array([v.co[:] for v in cd.data.vertices])
rim = set()
lay = cd.data.attributes.get("rim")
if lay is not None:
    for p in cd.data.polygons:
        if lay.data[p.index].value:
            rim.update(p.vertices)
m = (co[:, 0] > 0.07) & (co[:, 0] < 0.16) & (co[:, 2] > 0.955) & (co[:, 2] < 0.99) & (co[:, 1] < -0.12)
I = np.nonzero(m)[0]
for i in I[np.argsort(co[I, 2])]:
    print(i, np.round(co[i] * 100, 2), "rim" if i in rim else "")
