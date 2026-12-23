"""refit.py: Blender -b --factory-startup -P refit.py -- IN.blend OUT.blend OLD.json NEW.json : move body, head, clothes and joints of the Blender work file from the old Unreal body shape to the new one."""
import bpy,sys,json,math
import numpy as np
from mathutils import Matrix,Quaternion,Vector
from mathutils.kdtree import KDTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
o,n=[json.load(open(f)) for f in A[2:4]]; F=np.array([.01,-.01,.01])
P=np.vstack([np.array(o[k])*F for k in('Body','Face')]); N=np.vstack([np.array(n[k])*F for k in('Body','Face')]); D=N-P; print('Q move max mm',(np.linalg.norm(D,axis=1).max()*1000).round(1))
kd=KDTree(len(P)); [kd.insert(p,i) for i,p in enumerate(P)]; kd.balance()
for ob in list(O):
    if ob.type!='MESH': continue
    M=ob.matrix_world; I=M.inverted(); k=6 if ob.name in('Body','FaceHead') else 60; V=[M@v.co for v in ob.data.vertices]; R=np.zeros((len(V),3))
    for i,v in enumerate(V):
        L=kd.find_n(v,k); s=max(L[0][2],.0005) if k==6 else max(L[0][2],.012); w=np.array([math.exp(-(d/s-L[0][2]/s)**2*.7) if k>6 else 1/(d+.0004)**2 for _,_,d in L]); R[i]=(w[:,None]*D[[j for _,j,_ in L]]).sum(0)/w.sum()
    if k>6 and 'Cardigan' in ob.name:   # the knit near the neck moves as one piece: no dents from the hollows of the skin
        nk=np.array(n['bones']['neck_01'][:3])*F; Vn=np.array([v[:] for v in V]); w=np.clip((.20-np.linalg.norm(Vn+R-nk,axis=1))/.06,0,1); ix=np.nonzero(w>0)[0]; kc=KDTree(len(ix)); [kc.insert(V[i],a) for a,i in enumerate(ix)]; kc.balance(); NB=[[ix[j] for _,j,_ in kc.find_range(V[i],.030)] for i in ix]
        for _ in range(4):
            R2=R.copy()
            for i,q in zip(ix,NB): R2[i]=R[i]*(1-w[i])+R[q].mean(0)*w[i]
            R=R2
        print('Q neck of the knit smoothed',len(ix))
    if ob.name=='Trousers':   # lower legs: one even linear move for each leg, so that the hem stays straight and does not follow the foot
        Vn=np.array([v[:] for v in V])
        for sg in(1,-1):
            q=(P[:,0]*sg>0)&(P[:,2]>.09)&(P[:,2]<.40)&(abs(P[:,0])<.35); X=np.c_[P[q],np.ones(q.sum())]; cf=np.linalg.lstsq(X,D[q],rcond=None)[0]; f=Vn[:,0]*sg>0; w=np.clip((.36-Vn[f,2])/.12,0,1)[:,None]; w=w*w*(3-2*w); R[f]=R[f]*(1-w)+(np.c_[Vn[f],np.ones(f.sum())]@cf)*w
    for v,p,r in zip(ob.data.vertices,V,R): v.co=I@(p+Vector(r))
    ob.data.update()
    if ob.data.shape_keys: print('Q WARN shape keys',ob.name)
arm=next(a for a in O if a.type=='ARMATURE' and a.name=='root'); bpy.context.view_layer.objects.active=arm; arm.hide_set(False); arm.hide_viewport=False; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
S=Matrix(((1,0,0),(0,-1,0),(0,0,1)))
def mat(b): t=Vector([b[0]*.01,-b[1]*.01,b[2]*.01]); q=Quaternion((b[6],b[3],b[4],b[5])).to_matrix(); return t,S@q@S
W=arm.matrix_world; WI=W.inverted(); mv=0; ang=0; E=arm.data.edit_bones
for b in E: b.use_connect=False
new={}
for b in E:
    if b.name in o['bones'] and b.name in n['bones']:
        t0,r0=mat(o['bones'][b.name]); t1,r1=mat(n['bones'][b.name]); r=r1@r0.inverted(); X=W@b.matrix; q=Matrix.Translation(t1-t0+X.translation)@(r@X.to_3x3()).to_4x4(); new[b.name]=(WI@q,b.length); mv=max(mv,(t1-t0).length); ang=max(ang,r.to_quaternion().angle)
for k,(m,l) in new.items(): E[k].matrix=m; E[k].length=l
bpy.ops.object.mode_set(mode='OBJECT'); print('Q joints',len(new),'max move mm',round(mv*1000,1),'max turn deg',round(math.degrees(ang),2)); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
