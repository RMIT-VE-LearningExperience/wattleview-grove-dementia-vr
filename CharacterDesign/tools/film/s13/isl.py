import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False)
for n in('David_Polo','David_Badge'):
    o=bpy.data.objects[n]; me=o.data; N=len(me.vertices); p=list(range(N))
    def f(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for e in me.edges: p[f(e.vertices[0])]=f(e.vertices[1])
    C={}; [C.setdefault(f(i),[]).append(i) for i in range(N)]; V=np.array([v.co for v in me.vertices])*100; mt={}
    for q in me.polygons: mt.setdefault(f(q.vertices[0]),set()).add(me.materials[q.material_index].name)
    vg={g.index:g.name for g in o.vertex_groups}
    for k,q in sorted(C.items(),key=lambda x:-len(x[1])):
        s=np.ptp(V[q],axis=0)
        if s.max()<4: continue
        W={}
        for i in q:
            for g in me.vertices[i].groups: W[vg[g.group]]=W.get(vg[g.group],0)+g.weight/len(q)
        print('Q',n,len(q),mt.get(k),'size',s.round(1),'centre',V[q].mean(0).round(1),[(a,round(b,2)) for a,b in sorted(W.items(),key=lambda x:-x[1])[:4]])
