"""post82.py -- IN.blend OUT.blend : after finish82: new texture directions for the trousers (four panels, as real trousers), turned faces of the neck band, one rib direction in the hem"""
import bpy,sys,math,numpy as np,bmesh; from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; S=bpy.context.scene
c=O['Maria_Cardigan']; me=c.data; n=0
for p in me.polygons:
    if me.materials[p.material_index].name=='M_rib' and p.normal[1]>.5 and p.center[1]<-.12 and abs(p.center[0])<.03 and p.area>3e-6 and (c.matrix_world@p.center)[2]>1.13: p.flip(); n+=1
me.update(); print('Q turned',n)
V=np.array([(c.matrix_world@v.co)[:] for v in me.vertices]); rb=[p for p in me.polygons if me.materials[p.material_index].name=='M_rib' and V[list(p.vertices)].mean(0)[2]<1.0 and abs(V[list(p.vertices)].mean(0)[0])<.27]; Z=np.array([V[list(p.vertices)].mean(0) for p in rb]); G=np.array([max(p.vertices)>=8583 and min(p.vertices)<11469 for p in rb])
print('Q rib z hist',[(round(z,2),int(((abs(Z[:,2]-z)<.005)&(abs(Z[:,0])>.05)).sum())) for z in np.arange(.76,1.0,.01)])
ur=me.uv_layers[0].data; n=0
for p in rb:   # the rib map does not repeat without a step: keep the repeat line in the fold at the bottom of the hem
    if all(v<8583 or v>=11469 for v in p.vertices) and V[list(p.vertices)].mean(0)[2]<.90:
        for l in p.loop_indices: ur[l].uv[1]-=.786; n+=1
print('Q hem loops',n)
tro=O['Trousers']; tm=tro.data; Q=np.array([(tro.matrix_world@v.co)[:] for v in tm.vertices]); up=np.clip((.50-Q[:,2])/.41,0,1)*.030; Q[:,2]+=up; ti=tro.matrix_world.inverted()
for v,q in zip(tm.vertices,Q): v.co=ti@Vector(q)   # the hem is above the slipper
F=[list(p.vertices) for p in tm.polygons]; MAT=[tm.materials[p.material_index].name for p in tm.polygons]; C=np.array([Q[f].mean(0) for f in F])
def mid(z,sg,h=.02):
    m=(abs(Q[:,2]-z)<h)&(Q[:,0]*sg>.002); return (Q[m][:,1].min()+Q[m][:,1].max())/2
zs=np.arange(.10,.93,.02); my={sg:np.array([mid(z,sg) for z in zs]) for sg in(1,-1)}
for sg in my:
    for _ in range(4): my[sg]=np.convolve(np.pad(my[sg],1,'edge'),[.25,.5,.25],'valid')
lab=np.array([9 if m!='M_trousers' else (0 if c_[0]>0 else 1)+(0 if c_[1]<np.interp(c_[2],zs,my[1 if c_[0]>0 else -1]) else 2) for c_,m in zip(C,MAT)])
nb=[[] for _ in F]; em={}
for k,f in enumerate(F):
    for a,b in zip(f,f[1:]+f[:1]): em.setdefault((min(a,b),max(a,b)),[]).append(k)
for q in em.values():
    if len(q)==2: nb[q[0]].append(q[1]); nb[q[1]].append(q[0])
for _ in range(6):   # straight side seams
    l2=lab.copy()
    for k in range(len(F)):
        if lab[k]!=9 and len(nb[k])>=3:
            q=[lab[j] for j in nb[k] if lab[j]!=9 and lab[j]%2==lab[k]%2]
            if q.count((lab[k]+2)%4)>=3: l2[k]=(lab[k]+2)%4
    lab=l2
G={g.index:g.name for g in tro.vertex_groups}; n=0   # the hem hangs from the lower leg: with weight on the foot it folds when the foot turns
for v in tm.vertices:
    mv={}; 
    for g in list(v.groups):
        k=G[g.group]
        if k.split('_')[0] in('foot','ankle','ball','bigtoe','littletoe') or 'toe' in k: mv[g.group]=(k[-1],g.weight)
    for i,(sd,w) in mv.items(): tro.vertex_groups[i].remove([v.index]); tro.vertex_groups['calf_twist_01_'+sd].add([v.index],w,'ADD')
    n+=bool(mv)
print('Q hem weights',n)
me2=bpy.data.meshes.new('uv'); me2.from_pydata([tuple(p) for p in Q],[],F); ob=O.new('uv',me2); S.collection.objects.link(ob); me2.uv_layers.new(name='UVMap'); b=bmesh.new(); b.from_mesh(me2); b.faces.ensure_lookup_table()
for e in b.edges:
    if len(e.link_faces)==2 and lab[e.link_faces[0].index]!=lab[e.link_faces[1].index]: e.seam=True
b.to_mesh(me2); b.free(); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
U0=[np.array([me2.uv_layers[0].data[l].uv[:] for l in f.loop_indices]) for f in me2.polygons]; ul=tm.uv_layers[0].data; dr=np.array([0,0,1.]); PL=[list(p.loop_indices) for p in tm.polygons]
# one scale and one turn for each connected piece
seen=np.zeros(len(F),int)-1; n=0
for k in range(len(F)):
    if seen[k]>=0 or lab[k]==9: continue
    st=[k]; seen[k]=n
    while st:
        i=st.pop()
        for j in nb[i]:
            if seen[j]<0 and lab[j]==lab[k]: seen[j]=n; st.append(j)
    n+=1
for i in range(n):
    idx=np.nonzero(seen==i)[0]; a3=a2=0; g2=np.zeros(2)
    for k in idx:
        q=F[k]; p0,p1,p2=Q[q[0]],Q[q[1]],Q[q[2]]; u0,u1,u2=U0[k][:3]; Du=np.array([u1-u0,u2-u0]); dt=np.linalg.det(Du)
        if abs(dt)<1e-12: continue
        a3+=np.linalg.norm(np.cross(p1-p0,p2-p0)); a2+=abs(dt); g2+=np.linalg.solve(Du,np.array([(p1-p0)@dr,(p2-p0)@dr]))*abs(dt)
    sc=math.sqrt(a3/max(a2,1e-12)); an=math.pi/2-math.atan2(g2[1],g2[0]); R=np.array([[math.cos(an),-math.sin(an)],[math.sin(an),math.cos(an)]])*sc; st=[]
    for k in idx:
        w=U0[k]@R.T
        for l,x in zip(PL[k],w): ul[l].uv=x
        q=Q[F[k]]; st.append(np.linalg.norm(w[1]-w[0])/max(1e-6,np.linalg.norm(q[1]-q[0])))
    if len(idx)>20: print('Q panel',i,'faces',len(idx),'stretch 2 50 98 %',np.percentile(st,[2,50,98]).round(2))
O.remove(ob); print('Q pieces',n); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
