"""fithair.py (Blender -b -P ... -- HAIR.npz FACE.verts.json OUT.abc PREVIEW.png [opts]) : moves the Study 10 hair (our own curves) to the head of an Unreal character.
1 similarity fit of the old head to the new head, 2 smooth local displacement, 3 push strands out of the skin, 4 Alembic export. Points are written in Unreal component space (cm, face looks to +Y)."""
import bpy,sys,json,math,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; Z=np.load(a[0]); F=np.array(json.load(open(a[1])),float).reshape(-1,3)[:24049]; O=dict(gap=.12,keep=1.0,vol=0.0,step=1); O.update(eval('dict(%s)'%(a[4] if len(a)>4 else '')))
P,C,R,G,v=Z['P'].astype(float),Z['C'],Z['R'],Z['G'],Z['v'].astype(float)
ks=~np.isin(G,O.get('drop',())); kp=np.repeat(ks,C); P=P[kp]; C=C[ks]; G=G[ks]   # drop=(11,) leaves out strand groups
P=P*100*[1,-1,1]; v=v*100*[1,-1,1]        # metres to cm, face from -Y to +Y; Unreal is left-handed: flip Y only, else the hair is mirrored
used=np.zeros(len(v),bool); used[np.unique(Z['t'])]=1; v=v[used]
def kd(X):
    k=KDTree(len(X)); [k.insert(x,i) for i,x in enumerate(X)]; k.balance(); return k
top=F[:,2].max(); T=F[F[:,2]>top-24]; kt=kd(T); s=1.;Rm=np.eye(3)
hv=v[v[:,2]>v[:,2].max()-23]; hv=hv[np.random.default_rng(1).permutation(len(hv))[:5000]]
best=None
for yaw in (-25,-12,0,12,25):
    c,q=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); Rm=np.array([[c,-q,0],[q,c,0],[0,0,1]]); s=1.; X=hv@Rm.T; t=np.array([*(T[:,:2].min(0)+T[:,:2].max(0))/2-(X[:,:2].min(0)+X[:,:2].max(0))/2,top-X[:,2].max()])
    for it in range(45):
        X=s*hv@Rm.T+t; N=[kt.find(x) for x in X]; Y=T[[n[1] for n in N]]; d=np.array([n[2] for n in N]); w=d<=np.quantile(d,.85); A,B=hv[w],Y[w]; ma,mb=A.mean(0),B.mean(0); U,S,Vt=np.linalg.svd((B-mb).T@(A-ma)); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); Rm=U@D@Vt; s=float((S*np.diag(D)).sum()/((A-ma)**2).sum()); s=min(1.12,max(.9,s)); t=mb-s*Rm@ma
    e=np.median(d); print('ICP yaw',yaw,'median %.3f p90 %.3f scale %.3f'%(e,np.quantile(d,.9),s),np.round(t,2))
    if best is None or e<best[0]: best=(e,s,Rm.copy(),t.copy())
_,s,Rm,t=best; mv=lambda X: s*X@Rm.T+t
P,v=mv(P),mv(v); print('ROT',np.round(np.degrees([math.atan2(Rm[1,0],Rm[0,0]),math.asin(-Rm[2,0]),math.atan2(Rm[2,1],Rm[2,2])]),1))
# 2 smooth displacement old skin -> new skin
import os
tri=np.array(json.load(open('/tmp/star4/face_tris.json')))[:,[0,2,1]]; bv=BVHTree.FromPolygons([tuple(x) for x in F],[tuple(int(i) for i in x) for x in tri])
ck=F.mean(0); fc=F[tri].mean(1); nn=np.cross(F[tri[:,1]]-F[tri[:,0]],F[tri[:,2]]-F[tri[:,0]]); print('OUTWARD %.2f'%np.mean(((fc-ck)*nn).sum(1)>0)); sk=v[v[:,2]>top-26]; sk=sk[np.random.default_rng(2).permutation(len(sk))[:6000]]; dv=np.array([np.array(bv.find_nearest(Vector(x))[0])-x for x in sk]); L=np.linalg.norm(dv,axis=1); dv[L>1.5]*=(1.5/L[L>1.5])[:,None]
g=1.0; key=np.floor(P/g).astype(int); u,inv=np.unique(key,axis=0,return_inverse=True); cc=(u+.5)*g   # displacement on a 1 cm grid, then trilinear
def disp(c): d2=((sk-c)**2).sum(1); m=d2.min(); w=np.exp(-(d2-m)/(2*1.6**2)); return (w[:,None]*dv).sum(0)/w.sum()
corners={}
def D8(P):
    f=P/g; b=np.floor(f).astype(int); r=f-b; out=np.zeros_like(P)
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):
                q=b+[i,j,k]; uu,iv=np.unique(q,axis=0,return_inverse=True); val=np.array([corners.setdefault(tuple(x),None) if corners.get(tuple(x)) is not None else corners.__setitem__(tuple(x),disp(x*g)) or corners[tuple(x)] for x in uu]); w=np.where(i,r[:,0],1-r[:,0])*np.where(j,r[:,1],1-r[:,1])*np.where(k,r[:,2],1-r[:,2]); out+=w[:,None]*val[iv.ravel()]
    return out
P=P+D8(P); st=np.r_[0,np.cumsum(C)]; root=st[:-1]
# parameter along the strand
tt=np.concatenate([np.linspace(0,1,c) for c in C]); sid=np.repeat(np.arange(len(C)),C)
if O['vol']:   # more volume: move away from the head axis, soft from the root
    cx=F[F[:,2]>top-16].mean(0); d=P-[cx[0],cx[1],top-11]; d/=np.linalg.norm(d,axis=1)[:,None]; P=P+d*(O['vol']*np.clip(tt*3,0,1)*np.clip((P[:,2]-(top-17))/6,0,1))[:,None]
if O.get('crown'):   # rounder top: raise the middle of the head, lower the back corner
    cy=F[F[:,2]>top-16].mean(0)[1]; y=P[:,1]-cy; h=np.clip((P[:,2]-(top-6))/6,0,1); h=h*h*(3-2*h); k=np.clip(tt*8,0,1)
    P[:,2]+=O['crown']*h*k*np.cos(np.pi/2*np.clip(np.abs(y+1.5)/10,0,1))**1.0*np.clip((9-y)/6,0,1); bk=np.clip((-y-5)/6,0,1); P[:,1]+=.9*O['crown']*h*k*bk; P[:,2]-=.5*O['crown']*h*k*bk
if O.get('round'):   # no hard corner at the crown: squeeze what lies outside an ellipsoid (round = part of the excess that goes)
    zc=top-9.5; cy=F[F[:,2]>top-16].mean(0)[1]; u=P[:,2]>zc; lay=np.abs(P[:,2]-zc)<1; rx=np.quantile(np.abs(P[lay,0]),.99); rb=cy-np.quantile(P[lay&(np.abs(P[:,0])<5),1],.02); rf=np.quantile(P[lay,1],.98)-cy; rz=np.quantile(P[(np.abs(P[:,1]-cy)<2)&(np.abs(P[:,0])<5),2],.97)-zc
    d=(P-[0,cy,zc])/np.where((P[:,1]<cy)[:,None],[rx,rb,rz],[rx,rf,rz]); r=(np.abs(d)**2.6).sum(1)**(1/2.6); w=np.clip((P[:,2]-zc)/5,0,1)*np.clip((cy+3-P[:,1])/5,0,1); q=np.where(r>1,1-O['round']*(1-1/np.maximum(r,1e-6))*w,1); P=[0,cy,zc]+(P-[0,cy,zc])*q[:,None]; print('ROUND',rx.round(1),rb.round(1),rf.round(1),rz.round(1),'moved',int((q<1).sum()),'max r',r[u].max().round(2))
if O.get('temple'):   # the hair at the temple comes down to the top of the ear: no bald skin between them
    for sg in(1,-1):
        h=F[F[:,2]>top-20]; e=h[h[:,0]*sg>(h[:,0]*sg).max()-1.2]; c=np.array([0,e[:,1].max()+.6,e[:,2].max()+.8]); d=(P-c)[:,1:]; w=np.exp(-(d[:,0]/2.6)**2-(d[:,1]/2.0)**2)*np.clip((P[:,0]*sg-3.5)/2,0,1); w*=np.clip(tt*4,0,1); P[:,2]-=O['temple']*w; P[:,0]-=sg*.35*O['temple']*w; print('TEMPLE',sg,int((w>.3).sum()),c.round(1))
# 3 collision
gap=O['gap']; n=0
near=np.linalg.norm(P-[*F[F[:,2]>top-16].mean(0)[:2],top-10],axis=1)<16
for i in np.nonzero(near)[0]:
    r=bv.find_nearest(Vector(P[i]),2.0)
    if r[0] is None: continue
    h=(Vector(P[i])-r[0]).dot(r[1]); want=-.05 if tt[i]==0 else gap*min(1,tt[i]*6)
    if h<want: P[i]=np.array(r[0]+r[1]*want); n+=1
rt=P[root]; dd=np.array([bv.find_nearest(Vector(x))[3] for x in rt]); print('PUSHED',n,'of',len(P),'root distance median %.3f max %.2f'%(np.median(dd),dd.max())); print('BOUNDS',P.min(0),P.max(0),'STRANDS',len(C))
np.savez(a[2].replace('.abc','.npz'),P=P.astype(np.float32),C=C,G=G)
bpy.ops.wm.read_factory_settings(use_empty=True)
cu=bpy.data.hair_curves.new('Hair'); cu.add_curves([int(c) for c in C]); cu.points.foreach_set('position',P.astype(np.float32).ravel()); w=np.full(len(P),.0045,np.float32)*(1-.5*tt); cu.points.foreach_set('radius',w.astype(np.float32)); ob=bpy.data.objects.new('Hair',cu); bpy.context.scene.collection.objects.link(ob); ob.select_set(True)
bpy.ops.wm.alembic_export(filepath=a[2],selected=True,start=1,end=1,export_hair=False,export_particles=False,as_background_job=False)
# preview
me=bpy.data.meshes.new('F'); me.from_pydata([tuple(x) for x in F],[],[tuple(int(i) for i in x) for x in tri]); m=bpy.data.objects.new('F',me); bpy.context.scene.collection.objects.link(m); [setattr(p,'use_smooth',True) for p in me.polygons]
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=700; sc.render.resolution_y=800; sc.display.shading.light='MATCAP' if False else 'STUDIO'; sc.display.shading.color_type='OBJECT'; m.color=(.8,.6,.5,1); ob.color=(.35,.35,.38,1)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=38; cam.clip_end=500; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
for nme,yw in(('front',0),('left',60),('right',-60),('back',180)):
    y=math.radians(yw); mid=Vector((0,F[:,1].mean(),top-12)); co.location=mid+Vector((math.sin(y),math.cos(y),0))*150; co.rotation_euler=(mid-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=a[3].replace('.png','_%s.png'%nme); bpy.ops.render.render(write_still=True)
