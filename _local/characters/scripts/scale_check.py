"""Head scale of a fitted read against its target (system Python).

    python scale_check.py <fitted name> <target name> [...pairs]
"""
import json, os, sys
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache")
def load(n):
    return json.load(open(os.path.join(CACHE, "verts_%s.json" % n)))
def measure(a, t):
    n = 24049
    zs = [t[i*3+2] for i in range(n)]
    mid = (min(zs) + max(zs)) / 2.0
    idx = [i for i in range(n) if zs[i] > mid]
    ca = [sum(a[i*3+k] for i in idx)/len(idx) for k in range(3)]
    ct = [sum(t[i*3+k] for i in idx)/len(idx) for k in range(3)]
    num = sum((a[i*3+k]-ca[k])*(t[i*3+k]-ct[k]) for i in idx for k in range(3))
    den = sum((t[i*3+k]-ct[k])**2 for i in idx for k in range(3))
    # neck base band: lowest 5 % of the target z range
    lo = min(zs); band = [i for i in range(n) if zs[i] < lo + 0.05*(max(zs)-lo)]
    dzb = sum(a[i*3+2]-t[i*3+2] for i in band)/len(band)
    return num/den, ca[2]-ct[2], dzb
args = sys.argv[1:]
for f, t in zip(args[0::2], args[1::2]):
    s, dz, dzb = measure(load(f), load(t))
    print("%s vs %s: scale %.4f, upper head dz %.2f cm, neck base dz %.2f cm" % (f, t, s, dz, dzb))
