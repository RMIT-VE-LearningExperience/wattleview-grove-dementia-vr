import bpy,sys
from collections import Counter
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1],load_ui=False)
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data; e=[(me.vertices[a].co-me.vertices[b].co).length*100*o.matrix_world.to_scale()[0] for a,b in (x.vertices for x in me.edges)]; e.sort()
    N=len(me.vertices); p=list(range(N))
    def f(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for x in me.edges: p[f(x.vertices[0])]=f(x.vertices[1])
    c=Counter(f(i) for i in range(N)); print('Q',o.name,N,len(me.polygons),'edge med %.2f'%(e[len(e)//2] if e else 0),'islands',len(c),[k for _,k in c.most_common(6)],[m.name for m in me.materials][:8],Counter(len(q.vertices) for q in me.polygons).most_common(2))
