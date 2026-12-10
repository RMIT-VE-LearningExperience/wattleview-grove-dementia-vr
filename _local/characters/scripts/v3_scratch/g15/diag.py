import bpy, numpy as np, sys
P="C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p)
    o=bpy.data.objects["Cardigan"]
    mi=np.zeros(len(o.data.vertices),int)
    for poly in o.data.polygons:
        mi[list(poly.vertices)]=poly.material_index
    return np.array([v.co[:] for v in o.data.vertices]), mi, [m.name for m in o.data.materials]
A,mi,mn=load(P+"garments/v14/v14_final.blend"); B,_,_=load(P+"export/garments/v15/v15_work.blend")
d=B-A; m=np.linalg.norm(d,axis=1)
S=-0.05525
for thr in (0.03,0.02):
    idx=np.where(m>thr)[0]
    print("n>",thr,len(idx))
idx=np.argsort(-m)[:25]
for i in idx: print(i, mn[mi[i]], np.round(A[i]*100,1), "h=%.1f"%((A[i,2]-S)*100), np.round(d[i]*100,2))
H=(A[:,2]-S)*100
sel=np.where((H>118)&(m>0.005))[0]
print("n_top",len(sel))
for i in sel[np.argsort(-m[sel])][:12]: print("T",i, mn[mi[i]], np.round(A[i]*100,1), "h=%.1f"%H[i], np.round(d[i]*100,2))
