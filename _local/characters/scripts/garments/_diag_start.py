import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G
from mathutils import Vector
body, L = G.load_body(sys.argv[sys.argv.index("--")+1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(G.OUT_DIR, "_work", "Cardigan_start.blend"))
ob = bpy.data.objects["CardiganSim"]
me = ob.data
kb = me.shape_keys.key_blocks
flat = kb["flat"].data; basis = kb["Basis"].data
pc = me.attributes["piece"].data
fe = set(k for p in me.polygons for k in p.edge_keys)
import collections
bad = collections.defaultdict(list)
for e in me.edges:
    a,b = e.vertices
    if e.key not in fe: continue
    l0 = (flat[a].co-flat[b].co).length
    r = (basis[a].co-basis[b].co).length/max(l0,1e-6)
    if r > 1.8:
        m = (basis[a].co+basis[b].co)/2
        bad[pc[a].value].append((round(r,1), tuple(round(x,3) for x in m)))
for k,v in bad.items():
    v.sort(reverse=True)
    print("PIECE", k, len(v), v[:8])
    zs=[q[1][2] for q in v]; print("  z range", min(zs), max(zs), "x", min(abs(q[1][0]) for q in v), max(abs(q[1][0]) for q in v))
# seam gaps
lo = [e for e in me.edges if e.key not in fe]
g = sorted(((basis[e.vertices[0]].co-basis[e.vertices[1]].co).length, pc[e.vertices[0]].value, pc[e.vertices[1]].value, tuple(round(x,3) for x in basis[e.vertices[0]].co)) for e in lo)
print("GAPS top", g[-12:])
