"""longhem.py: Blender -b --factory-startup -P longhem.py -- IN.blend OUT.blend [front=.083] [back=.045] : Maria's trousers get their correct length. The front hem lies on the slipper, the back hem covers the top of the heel. The length is spread from the knee down, and the UV grows with it, so that the weave keeps its size."""
import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; zf=float(A[2]) if len(A)>2 else .083; zb=float(A[3]) if len(A)>3 else .045; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); o=bpy.data.objects['Trousers']; me=o.data; M=o.matrix_world; I=M.inverted()
V=np.array([(M@v.co)[:] for v in me.vertices]); K=.50; hem=V[:,2].min(); dz=np.zeros(len(V))
for sg in(1,-1):
    w=np.where((V[:,0]*sg>0)&(V[:,2]<K))[0]; lo=V[w][V[w][:,2]<hem+.03]; y0,y1=lo[:,1].min(),lo[:,1].max(); a=np.clip((V[w,1]-y0)/(y1-y0),0,1); a=a*a*(3-2*a); dz[w]=-(hem-(zf+(zb-zf)*a))*((K-V[w,2])/(K-hem))**1.35
# UV: change for each metre of height, median in each UV island
uv=me.uv_layers[0].data; n=len(uv); U=np.array([u.uv[:] for u in uv]); par=list(range(n))
def f(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
seen={}
for p in me.polygons:
    L=list(p.loop_indices)
    for a in L[1:]: par[f(a)]=f(L[0])
    for l in L:
        k=(me.loops[l].vertex_index,round(U[l][0],5),round(U[l][1],5)); 
        if k in seen: par[f(l)]=f(seen[k])
        else: seen[k]=l
G={}
for p in me.polygons:
    L=list(p.loop_indices)[:3]; q=V[[me.loops[l].vertex_index for l in L]]
    if q[:,2].mean()>.42 or q[:,2].mean()<hem+.012: continue
    e=np.stack([q[1]-q[0],q[2]-q[0]]); du=np.stack([U[L[1]]-U[L[0]],U[L[2]]-U[L[0]]]); nr=np.cross(e[0],e[1]); a=np.linalg.norm(nr)
    if a<1e-9 or abs(nr[2])/a>.4: continue
    J=np.linalg.pinv(e)@du; nr/=a; t=np.array([0,0,1])-nr*nr[2]; G.setdefault(f(L[0]),[]).append((t/t[2])@J)
mg={k:np.median(v,axis=0) for k,v in G.items()}; print('Q islands',[(np.round(v,2).tolist(),len(G[k])) for k,v in mg.items()][:8]); no=0
for l in range(n):
    v=me.loops[l].vertex_index
    if dz[v]:
        g=mg.get(f(l)); 
        if g is None: no+=1; continue
        uv[l].uv=U[l]+g*dz[v]
from mathutils import Vector
for i in np.where(dz)[0]: me.vertices[i].co=I@Vector(V[i]+[0,0,dz[i]])
print('Q hem',hem.round(3),'->',(V[:,2]+dz).min().round(3),'loops without island',no); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
