import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import v8common as C
OUT = os.path.join(C.CHAR, "garments", "v10")
def get(fn):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, fn))
    r = {}
    for n in ("Trousers", "Cardigan", "Blouse"):
        o = bpy.data.objects[n]
        r[n] = (np.array([o.matrix_world @ v.co for v in o.data.vertices]), )
    return r
A = get("v10_finish.blend"); B = get("v10_final.blend")
for n in A:
    a = A[n][0]; b = B[n][0][:len(a)]
    d = np.linalg.norm(a - b, axis=1)
    i = int(d.argmax())
    print("DIFF", n, len(a), len(B[n][0]), "max %.2f cm at %s, n>1mm %d" % (d.max() * 100, np.round(a[i] * 100, 1), (d > 0.001).sum()))
    m = (np.abs(a[:, 2] - 0.868) < 0.01) & (np.abs(a[:, 0]) < 0.08) & (a[:, 1] < 0)
    if m.any():
        print("   front z86.8: max move %.2f cm, mean dy %.2f cm" % (d[m].max() * 100, (b[m, 1] - a[m, 1]).mean() * 100))
