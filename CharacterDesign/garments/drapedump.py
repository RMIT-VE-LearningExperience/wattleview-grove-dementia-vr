"""drapedump.py: Blender -b --factory-startup -P drapedump.py -- IN.blend OUT.npz MESH [MESH...] : points (m, Blender axes), triangles, joint weights, islands and materials of garments, for posedrape.py"""
import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); D={}
for n in A[2:]:
    o=bpy.data.objects[n]; me=o.data; M=np.array(o.matrix_world); V=np.array([v.co[:] for v in me.vertices])@M[:3,:3].T+M[:3,3]; g=[x.name for x in o.vertex_groups]; me.calc_loop_triangles()
    F=np.array([t.vertices[:] for t in me.loop_triangles]); Fm=np.array([t.material_index for t in me.loop_triangles]); p=np.arange(len(V)); E=np.array([e.vertices[:] for e in me.edges])
    for _ in range(4000):
        q=p.copy(); np.minimum.at(q,E[:,0],p[E[:,1]]); np.minimum.at(q,E[:,1],p[E[:,0]]); q=q[q]
        if (q==p).all(): break
        p=q
    I=[];B=[];W=[]
    for v in me.vertices:
        for x in v.groups:
            if x.weight>1e-4: I.append(v.index);B.append(x.group);W.append(x.weight)
    D.update({n+'.V':V,n+'.F':F,n+'.Fm':Fm,n+'.isl':p,n+'.wi':np.array(I),n+'.wb':np.array(B),n+'.ww':np.array(W),n+'.g':np.array(g),n+'.m':np.array([m.name for m in me.materials])})
    u,c=np.unique(p,return_counts=True); k=np.argsort(-c)[:8]; print('Q',n,len(V),[(int(c[i]),np.round(V[p==u[i]].min(0),2).tolist(),np.round(V[p==u[i]].max(0),2).tolist(),me.materials[me.polygons[next(q.index for q in me.polygons if p[q.vertices[0]]==u[i])].material_index].name) for i in k])
np.savez(A[1],**D)
