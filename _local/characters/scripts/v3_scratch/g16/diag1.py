import bpy, bmesh, numpy as np
P="C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
S=-0.05525
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p)
    o=bpy.data.objects["Cardigan"]
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    nb=[[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]; bm.free()
    return np.array([v.co[:] for v in o.data.vertices]), nb
A,nb=load(P+"garments/v14/v14_final.blend"); B,_=load(P+"export/garments/v15/v15_work.blend")
def lap(V):
    return np.array([np.linalg.norm(V[i]-V[n].mean(0)) if n else 0 for i,n in enumerate(nb)])
la,lb=lap(A),lap(B)
H=(A[:,2]-S)*100
back=A[:,1]>0.02
for h0 in range(96,134,2):
    m=back&(H>=h0)&(H<h0+2)
    if m.sum()==0: continue
    print("ROUGH h%d n=%d v14 p99=%.2fmm max=%.2f  v15 p99=%.2f max=%.2f"%(h0,m.sum(),np.percentile(la[m],99)*1000,la[m].max()*1000,np.percentile(lb[m],99)*1000,lb[m].max()*1000))
d=B-A
for h0 in range(110,134,2):
    m=back&(H>=h0)&(H<h0+2)&(np.abs(A[:,0])<0.12)
    dy=d[m,1]*100
    print("DY h%d mean %.2f sd %.2f min %.2f max %.2f  dz sd %.3f"%(h0,dy.mean(),dy.std(),dy.min(),dy.max(),d[m,2].std()*100))
# edge-length stats of neighbor differences in displacement
dd=np.array([np.abs(d[i,1]-d[n,1]).max() if n else 0 for i,n in enumerate(nb)])
m=back&(H>110)
idx=np.where(m)[0][np.argsort(-dd[m])[:15]]
for i in idx: print("JUMP",i,np.round(A[i]*100,1),"h%.1f"%H[i],"ddy %.2fcm"%(dd[i]*100), "dy %.2f"%(d[i,1]*100))
