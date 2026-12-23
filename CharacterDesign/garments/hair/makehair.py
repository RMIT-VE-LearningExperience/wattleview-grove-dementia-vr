"""makehair.py (Blender -b -P ... -- FACE.verts.json OUT.abc PREVIEW.png [opts]) : makes the hair of Enzo from nothing: swept back from the forehead, volume on top, waves, curls behind the ears to the nape, one loose lock at his left temple.
Points in Unreal component space (cm, face looks to +Y, his left is +X). Two levels of locks: big waves share a phase, small locks taper to a point."""
import bpy,sys,json,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; O=dict(n=30000,locks=1500,top=3.0,side=1.9,back=2.3,nape=2.1,wave=.55,wl=6.5,curl=.55,len=1.,seed=3,lift=1.0); O.update(eval('dict(%s)'%(a[3] if len(a)>3 else ''))); rng=np.random.default_rng(O['seed'])
F=np.array(json.load(open(a[0])),float).reshape(-1,3)[:24049]; import os
tri=np.array(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/data/face_tris.json')))[:,[0,2,1]]; top=F[:,2].max()
# head without ears: smooth the ears flat
E=(np.abs(F[:,0])>5.6)&(F[:,1]<2.6)&(F[:,1]>-5.0)&(F[:,2]<top-8)&(F[:,2]>top-19); S=F.copy(); _,inv=np.unique(np.round(F,4),axis=0,return_inverse=True); inv=inv.ravel(); ed=np.unique(np.sort(np.r_[tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]],1),axis=0); nk=inv.max()+1
W=np.zeros((nk,3)); np.add.at(W,inv,F); cnt=np.bincount(inv,minlength=nk); W/=cnt[:,None]; EM=np.zeros(nk,bool); EM[inv[E]]=1; e=inv[ed]; e=e[e[:,0]!=e[:,1]]; deg=np.bincount(e.ravel(),minlength=nk).clip(1)
for _ in range(700): X=np.zeros_like(W); np.add.at(X,e[:,0],W[e[:,1]]); np.add.at(X,e[:,1],W[e[:,0]]); X/=deg[:,None]; W[EM]=X[EM]
for _ in range(6): X=np.zeros_like(W); np.add.at(X,e[:,0],W[e[:,1]]); np.add.at(X,e[:,1],W[e[:,0]]); X/=deg[:,None]; q=W[:,2]<top-3; W=W*.5+X*.5
S=W[inv]; tl=[tuple(int(i) for i in t) for t in tri]; fn=np.cross(S[tri[:,1]]-S[tri[:,0]],S[tri[:,2]]-S[tri[:,0]]); flip=np.mean(((S[tri].mean(1)-S.mean(0))*fn).sum(1)>0)<.5
if flip: tri=tri[:,[0,2,1]]; tl=[tuple(int(i) for i in t) for t in tri]; fn=-fn
bs=BVHTree.FromPolygons([tuple(x) for x in S],tl); bv=BVHTree.FromPolygons([tuple(x) for x in F],tl); print('Q ears flat to x',np.abs(S[E,0]).max().round(2),'flip',flip)
VN=np.zeros((nk,3)); [np.add.at(VN,inv[tri[:,i]],fn) for i in range(3)]; VN/=np.linalg.norm(VN,axis=1)[:,None].clip(1e-9); VN=VN[inv]
ip=lambda x,xs,ys:np.interp(x,xs,ys)
def scalp(p):
    x,y,d=np.abs(p[:,0]),p[:,1],top-p[:,2]
    front=(d<ip(x,[0,1.5,3,4.5,6],[3.5,3.3,3.0,3.1,3.4])); side=y<ip(d,[3.4,5,7,9,11.5,12],[6.7,5.8,5.2,4.6,4.0,-9]); ear=(d>9.0)&(y>-3.0)&(y<2.3); low=d<ip(y,[-9,-3,2.3,4],[19.3,17.5,11.8,11.8]); return (front|side)&~ear&low&((y<8.5)|front)
# roots
ar=np.linalg.norm(fn,axis=1); ce=S[tri].mean(1); ok=scalp(ce)|scalp(S[tri[:,0]]); ar=ar*ok
def sample(n):
    f=rng.choice(len(tri),n,p=ar/ar.sum()); r=rng.random((n,2)); m=r.sum(1)>1; r[m]=1-r[m]; b=np.c_[1-r.sum(1),r]; p=(S[tri[f]]*b[:,:,None]).sum(1); N=(VN[tri[f]]*b[:,:,None]).sum(1); k=scalp(p); return p[k],N[k]/np.linalg.norm(N[k],axis=1)[:,None]
g=rng.normal(size=(14,3))*.42; gp=rng.random((14,4))*2*np.pi
def noise(p,i): return np.sin(p@g[2*i].T+gp[2*i,0])*.6+np.sin(p@g[2*i+1].T*1.7+gp[2*i+1,1])*.4   # smooth, about -1..1
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def fields(q,n):
    d=top-q[:,2]; y=q[:,1]; sx=np.tanh(q[:,0]/2.2); up=sm((n[:,2]-.25)/.55); bk=sm((-y-1.5)/4.0); lowd=sm((d-8.5)/4)
    fr=sm((y-1)/6); D=np.c_[sx*(.06+.24*np.clip(np.abs(q[:,0])/5,0,1))+fr*(O.get('sweep',.55)*np.tanh((q[:,0]+1.8)/1.6)+.35*noise(q*1.3,4)),-np.ones(len(q)),np.zeros(len(q))]*up[:,None]+np.c_[np.zeros(len(q)),-1+.75*bk,-.38-.95*bk]*(1-up)[:,None]
    D+=np.c_[np.zeros((len(q),2)),-1.2*lowd*bk]; vol=O['top']*up+(1-up)*(O['side']*(1-bk)+O['back']*bk); vol=vol*(1-lowd*bk)+O['nape']*lowd*bk; return D,vol
unit_=lambda a:a/np.linalg.norm(a,axis=1)[:,None].clip(1e-6)
def near(P):
    q=np.empty_like(P); n=np.empty_like(P)
    for i,p in enumerate(P): r=bs.find_nearest(Vector(p)); q[i]=r[0]; n[i]=r[1]
    return q,n
def grow(p0,n0,lam,L,ph,am,M=30):
    N=len(p0); ds=L/(M-1); q=p0.copy(); nn=n0.copy(); path=np.empty((N,M,3)); path[:,0]=p0; D,vol=fields(q,nn); d=n0*1.0; hh=np.zeros(N); fr=sm((p0[:,1]-3)/4)*sm((n0[:,2]-.2)/.4); T=None
    for k in range(1,M):
        s=k*ds; D,vol=fields(q,nn); D=D-(D*nn).sum(1)[:,None]*nn; D/=np.linalg.norm(D,axis=1)[:,None].clip(1e-6); T=D if T is None else T*.62+D*.38; T=T-(T*nn).sum(1)[:,None]*nn; T/=np.linalg.norm(T,axis=1)[:,None].clip(1e-6)
        rise=sm(s/(2.6+1.6*fr)); go=np.clip((s-.35)/(1.2+2.0*fr),.12,1); q=q+T*(ds*go)[:,None]
        hang=q[:,2]<top-O.get('fall',17.5)   # below the skull the hair hangs free along the neck
        q2,n2=near(q); bkw=sm((-q[:,1]-1.0)/3.)*sm((top-q[:,2]-O.get('fall',17.5)+1.5)/3.0) if 'fall' in O else hang*.5; q3=q2*(1-bkw)[:,None]+q*bkw[:,None]
        if 'fall' in O: inn=((q-q2)*n2).sum(1)<0; q3=np.where((inn&(bkw>0))[:,None],q2,q3); T=np.where((bkw>.0)[:,None],unit_(T*(1-.45*bkw)[:,None]+np.array([0,-.10,-1.])*(.45*bkw)[:,None]),T)
        q2=q3; nn=nn*.55+n2*.45; nn/=np.linalg.norm(nn,axis=1)[:,None]; q=q2
        h=vol*(lam*(1+.22*fr)+.06)*rise; B=np.cross(T,nn); u=s/L; A=am*sm(u*1.6)*(1+O['curl']*sm((u-.62)/.38)); w=2*np.pi*s/(O['wl']*(1-.25*u))+ph
        path[:,k]=q+nn*(h+.75*A*np.sin(w)+.45*O['curl']*sm((u-.7)/.3))[:,None]+B*(A*np.cos(w))[:,None]
    return path
# big waves, then small locks
gpn,gnn=sample(int(O['locks']*1.0)); m=len(gpn); d=top-gpn[:,2]; y=gpn[:,1]; up=sm((gnn[:,2]-.25)/.55); bk=sm((-y-1.5)/4)
lam=rng.random(m)**.75; Ln=(15.5*up+(1-up)*(10.5*(1-bk)+15.0*bk))*ip(d,[0,6,12,19],O.get('lens',[1,1,.80,.46]))*(.84+.32*rng.random(m))*O['len']
ph=2.6*noise(gpn,0)+.55*rng.normal(size=m); am=O['wave']*(.75+.35*noise(gpn,2)+.25*rng.random(m)); GP=grow(gpn,gnn,lam,Ln,ph,am); M=GP.shape[1]
# strands
from mathutils.kdtree import KDTree
kd=KDTree(m); [kd.insert(p,i) for i,p in enumerate(gpn)]; kd.balance(); rp,rn=sample(int(O['n'])); own=np.empty(len(rp),int); alt=own.copy()
for i,p in enumerate(rp): r=kd.find_n(p,4); own[i]=r[min(3,int(rng.exponential(.55)))][1]; alt[i]=r[1][1]
u=np.linspace(0,1,M); off=rp-gpn[own]; base=GP[own]; tight=O.get('tight',.90)*sm(u*1.5); wob=rng.normal(size=(len(rp),3))*.10; ro=rng.random((len(rp),1,1)); side=rng.normal(size=(len(rp),3)); side/=np.linalg.norm(side,axis=1)[:,None]
P=base+off[:,None]*(1-tight[None,:,None])+wob[:,None]*sm(u*2)[None,:,None]; rad=(.34*np.sqrt(rng.random(len(rp)))); P+=side[:,None]*(rad[:,None]*sm(u*1.8)*(1-.72*u**2))[:,:,None]
fly=rng.random(len(rp))<.05; f1=rng.normal(size=(len(rp),3))*.55; P[fly]+=(f1[fly][:,None]*(u**1.4)[None,:,None]); P[:,0]=rp-rn*.05
cut=rng.random(len(rp))*.22; K=(1-cut)[:,None]*u[None]; idx=K*(M-1); i0=np.floor(idx).astype(int).clip(0,M-2); t=(idx-i0)[...,None]; r=np.arange(len(rp))[:,None]; P=P[r,i0]*(1-t)+P[r,i0+1]*t; strands=[P]
if 'line' in O: # one soft end line round the back: middle of the nape lowest, up to the ears
    P=strands[0]; az=np.abs(np.arctan2(P[:,-1,0],-P[:,-1,1]))   # 0 = back
    lim=ip(az,[0,.5,1.0,1.5,2.0],O['line'])+rng.normal(size=len(P))*O.get('ragged',.55)+.8*noise(rp*1.4,5); dd=top-P[...,2]; ov=dd>lim[:,None]; has=ov.any(1)&(P[:,-1,1]<3.5); k_=np.where(has,ov.argmax(1),M-1).clip(4,M-1); f=k_/(M-1); idx=f[:,None]*u[None]*(M-1); i0=np.floor(idx).astype(int).clip(0,M-2); t=(idx-i0)[...,None]; r=np.arange(len(P))[:,None]; strands=[P[r,i0]*(1-t)+P[r,i0+1]*t]; print('Q cut at the line',int(has.sum()))
# the loose lock
def lock(ctrl,n,sp):
    c=np.array(ctrl,float); tt=np.linspace(0,len(c)-1,M); out=np.empty((M,3))
    for k,x in enumerate(tt):
        i=min(int(x),len(c)-2); f=x-i; p=[c[max(i-1,0)],c[i],c[i+1],c[min(i+2,len(c)-1)]]; out[k]=.5*((2*p[1])+(-p[0]+p[2])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(-p[0]+3*p[1]-3*p[2]+p[3])*f**3)
    o=rng.normal(size=(n,3))*sp; return out[None]+o[:,None]*(1.0-.75*sm(u*1.2))[None,:,None]+rng.normal(size=(n,3))[:,None]*.09*sm(u)[None,:,None]
Z=lambda x,y,d:(x,y,top-d)
def onface(x,d,off):   # a point in front of the skin
    h=bv.ray_cast(Vector((x,40,top-d)),Vector((0,-1,0))); return (x,(h[0].y if h[0] else 6.)+off,top-d)
if O.get('lock',1): strands+=[lock([Z(2.2,7.6,3.0),Z(3.0,8.6,1.0),onface(4.4,2.6,1.5),onface(5.3,4.4,.8),onface(5.7,6.2,.45),onface(5.5,7.6,.4),onface(5.9,8.6,.5)],170,.42),lock([Z(3.0,7.2,2.8),Z(4.2,8.0,.9),onface(5.6,2.8,1.4),onface(6.5,4.8,1.0),onface(6.9,6.6,1.0),onface(6.6,8.2,1.1),onface(7.1,9.2,1.4)],190,.46),lock([Z(1.4,7.6,3.0),Z(2.2,8.8,1.1),onface(3.6,2.5,1.4),onface(4.7,3.9,.8),onface(5.1,5.0,.6),onface(4.9,5.8,.6)],70,.30)]
# curls that stand out at the ears and beside the neck
for sg in (-1,1):
    for c in range(int(O.get('curls',26))):
        y0=rng.uniform(*O.get('cy',(-6.2,-2.6))); d0=rng.uniform(7.0,12.5); r0=bs.find_nearest(Vector((sg*9.,y0,top-d0))); p0=np.array(r0[0]); ln=rng.uniform(5.5,8.5)*O.get('cl',1.); outw=rng.uniform(.9,2.5)*O.get('cw',1.); fw=rng.uniform(-.8,1.8); fl=rng.uniform(.2,1.3)*rng.choice([1,.6,-.7,-.3]); e=lambda dx,dy,dz:tuple(p0+np.array([sg*dx,dy,-dz])); w=rng.uniform(-.6,.6)
        strands.append(lock([tuple(p0),e(outw*.75,-.3,ln*.16),e(outw+.35,w,ln*.42),e(outw*.75,fw*.5,ln*.68),e(outw*.95,fw,ln*.90),e(outw+fl,fw+.5*fl,ln*.98),e(outw+fl*1.3,fw+.6,ln*rng.uniform(.84,1.08))],int(rng.uniform(50,120)),.50))
P=np.concatenate(strands); n=0
for i in range(len(P)):   # out of the skin and the ears
    for k in range(1,M):
        r=bv.find_nearest(Vector(P[i,k]),1.6)
        if r[0] is None: continue
        h=(Vector(P[i,k])-r[0]).dot(r[1]); w=.10*min(1,k/4)
        if h<w: P[i,k]=np.array(r[0]+r[1]*w); n+=1
print('Q strands',len(P),'pushed',n,'bounds',P.reshape(-1,3).min(0).round(1),P.reshape(-1,3).max(0).round(1),'top of hair above skull',(P[...,2].max()-top).round(1)); C=np.full(len(P),M); np.savez(a[1].replace('.abc','.npz'),P=P.reshape(-1,3).astype(np.float32),C=C)
bpy.ops.wm.read_factory_settings(use_empty=True)
cu=bpy.data.hair_curves.new('Hair'); cu.add_curves([int(c) for c in C]); cu.points.foreach_set('position',P.astype(np.float32).ravel()); w=np.full(len(P)*M,.0045,np.float32)*(1-.5*np.tile(u,len(P))); cu.points.foreach_set('radius',w.astype(np.float32)); ob=bpy.data.objects.new('Hair',cu); bpy.context.scene.collection.objects.link(ob); ob.select_set(True)
bpy.ops.wm.alembic_export(filepath=a[1],selected=True,start=1,end=1,export_hair=False,export_particles=False,as_background_job=False)
me=bpy.data.meshes.new('F'); me.from_pydata([tuple(x) for x in F],[],tl); m_=bpy.data.objects.new('F',me); bpy.context.scene.collection.objects.link(m_); [setattr(p,'use_smooth',True) for p in me.polygons]
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=600; sc.render.resolution_y=640; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='OBJECT'; m_.color=(.8,.6,.5,1); ob.color=(.30,.20,.14,1)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=34; cam.clip_end=500; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
for nme,yw in(('front',0),('q',-45),('side',-90),('back',180)):
    y_=math.radians(yw); mid=Vector((0,F[:,1].mean(),top-11)); co.location=mid+Vector((math.sin(y_),math.cos(y_),0))*150; co.rotation_euler=(mid-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=a[2].replace('.png','_%s.png'%nme); bpy.ops.render.render(write_still=True)
