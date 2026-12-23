"""posmap.py: Blender -b --factory-startup -P posmap.py -- OUTFIT.blend OUT.npz : for each pixel of the body skin map (2048) on the right forearm: way along the arm from the wrist, and the direction round the arm"""
import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; B=O['Body']; me=B.data; arm=O['Maria_Cardigan'].find_armature(); J=lambda b:np.array((arm.matrix_world@arm.data.bones[b].head_local)[:])
V=np.array([(B.matrix_world@v.co)[:] for v in me.vertices]); h,e=J('hand_r'),J('lowerarm_r'); ax=(e-h)/np.linalg.norm(e-h); un=lambda v:v/np.linalg.norm(v)
rad=J('index_01_r')-J('pinky_01_r'); rad=un(rad-ax*(rad@ax)); dor=np.cross(ax,rad); th=J('thumb_02_r')-h; dor=dor if dor@th<0 else -dor; print('Q radial',rad.round(2),'dorsal',dor.round(2))
S=2048; uv=np.array([u.uv[:] for u in me.uv_layers[0].data]); me.calc_loop_triangles(); M=np.full((S,S,3),np.nan,np.float32)
for t in me.loop_triangles:
    P=V[list(t.vertices)]; d=P-h; al=d@ax
    if al.min()<-.05 or al.max()>.17 or np.linalg.norm(d-al[:,None]*ax,axis=1).max()>.06: continue
    q=uv[list(t.loops)]; q=np.c_[q[:,0]%1.0,1-q[:,1]%1.0]*S; lo=np.floor(q.min(0)).astype(int).clip(0,S-1)-1; hi=np.ceil(q.max(0)).astype(int).clip(0,S-1)+1; X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); a,b,c=q; D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(D)<1e-9: continue
    x,y=X+.5,Y+.5; w1=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/D; w2=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/D; m=(w1>-.08)&(w2>-.08)&(w1+w2<1.08); p=(1-w1-w2)[...,None]*P[0]+w1[...,None]*P[1]+w2[...,None]*P[2]; p=p-h
    M[Y[m],X[m]]=np.stack([p@ax,p@rad,p@dor],-1)[m]
ok=~np.isnan(M[...,0]); ys,xs=np.nonzero(ok); print('Q pixels',ok.sum(),'x',xs.min(),xs.max(),'y',ys.min(),ys.max()); np.savez_compressed(A[1],M=M)
