"""cloth.py: Blender -b --factory-startup -P cloth.py -- IN.blend(with Bodice) OUT.blend : cloth simulation. 1. the bodice relaxes with a little extra length (natural soft folds); 2. the gathered skirt falls from the waist seam."""
import bpy,sys,math,numpy as np,time
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; S=bpy.context.scene; S.gravity=(0,0,-9.81); S.unit_settings.scale_length=1
F=O['FitBody']; g={x.index:x.name for x in F.vertex_groups}; ARM=('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'); arm=np.array([sum(x.weight for x in v.groups if any(k in g[x.group] for k in ARM)) for v in F.data.vertices])
V=np.array([v.co[:] for v in F.data.vertices]); fc=[tuple(p.vertices) for p in F.data.polygons if arm[list(p.vertices)].max()<.6]; me=bpy.data.meshes.new('Col'); me.from_pydata(V.tolist(),[],fc); col=O.new('Col',me); S.collection.objects.link(col); m=col.modifiers.new('c','COLLISION'); col.collision.thickness_outer=.003; col.collision.cloth_friction=8
def sim(o,frames,rest,pin,**q):
    if o.data.shape_keys is None: o.shape_key_add(name='Basis')
    k=o.shape_key_add(name='rest'); k.data.foreach_set('co',rest.astype(np.float32).ravel()); k.value=0
    vg=o.vertex_groups.new(name='pin')
    for i in np.nonzero(pin>0)[0]: vg.add([int(i)],float(pin[i]),'REPLACE')
    c=o.modifiers.new('cl','CLOTH'); s=c.settings; s.vertex_group_mass='pin'; s.rest_shape_key=k; s.quality=q.get('quality',8); s.mass=q.get('mass',.15)*q.get('va',1e-5)*1000 if False else q['vm']; s.tension_stiffness=s.compression_stiffness=q.get('ten',15); s.shear_stiffness=q.get('shear',5); s.bending_stiffness=q.get('bend',.5); s.tension_damping=s.compression_damping=5; s.shear_damping=5; s.bending_damping=.5; s.air_damping=q.get('air',2); s.pin_stiffness=q.get('pin',1)
    cc=c.collision_settings; cc.collision_quality=3; cc.distance_min=.0025; cc.use_self_collision=q.get('self',False); cc.self_distance_min=.0016; cc.self_friction=3
    c.point_cache.frame_start=1; c.point_cache.frame_end=frames; S.frame_start=1; S.frame_end=frames; t=time.time()
    for f in range(1,frames+1): S.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); P=np.array([v.co[:] for v in e.data.vertices]); print('Q sim',o.name,frames,'%.0f s'%(time.time()-t),P.min(0).round(3),P.max(0).round(3)); return P
def bake(o,P,name):
    m=o.data.copy(); 
    n=O.new(name,m); S.collection.objects.link(n); n.shape_key_clear() if n.data.shape_keys else None; n.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); n.data.update(); n.vertex_groups.clear(); return n
B=O['Bodice']; at=lambda n:np.array([x.value for x in B.data.attributes[n].data]); P0=np.array([v.co[:] for v in B.data.vertices]); lp={k:at('loop_'+k) for k in('neck','armL','armR','waist')}
from mathutils.kdtree import KDTree
def dst(m):
    q=P0[m]; k=KDTree(len(q)); [k.insert(p,i) for i,p in enumerate(q)]; k.balance(); return np.array([k.find(p)[2] for p in P0])
dn=dst(lp['neck']>=0); da=dst((lp['armL']>=0)|(lp['armR']>=0)); dw=dst(lp['waist']>=0); ds=at('dseam')*0+1; sm=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
pin=np.maximum.reduce([1-sm((np.minimum(dn,da)-.006)/.022),1-sm((dw-.027)/.010),.0*dn]); pin[pin<.02]=0
R=P0.copy(); c=np.array([0,-.03,1.036]); R=(R-c)*[1.022,1.022,1.040]+c
if 'nobod' not in A:
    P=sim(B,45,R,pin,vm=.00005,ten=25,shear=12,bend=.25,air=5,quality=10); d=np.linalg.norm(P-P0,axis=1); print('Q bodice moved mm mean %.1f p95 %.1f max %.1f'%tuple(d_*1000 for d_ in(d.mean(),np.percentile(d,95),d.max()))); n=bake(B,P,'BodiceSim'); B.modifiers.clear()
    m=n.modifiers.new('c','COLLISION') if False else None
# --- skirt: rows from the waist seam to the hem; the flat cut shape = rest shape, gathered on the seam
w=np.argsort(lp['waist']); w=w[lp['waist'][w]>=0]; W=P0[w]; a0=np.arctan2(W[:,0],-(W[:,1]+.04)); ix=np.argsort(a0); W=W[ix]; Wc=np.vstack([W,W[:1]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Wc,axis=0),axis=1))]; per=L[-1]
Lz=.660; FULL=float(next((x[4:] for x in A if x.startswith('full')),1.7)); FL=.42; NC=400; NR=100; rng=np.random.default_rng(8); s=np.linspace(0,1,NC,endpoint=False)
gw=1+.45*np.convolve(np.r_[rng.normal(size=46)],[.25,.5,.25],'same')*1.3; gw=np.clip(gw,.45,1.9); edge=np.r_[0,np.cumsum(gw)]/gw.sum(); ph=np.interp(s,edge,np.arange(47)); u=np.array([np.interp((x%1)*per,L,Wc[:,k]) for x in s for k in range(3)]).reshape(-1,3); tn=np.roll(u,-1,0)-np.roll(u,1,0); tn/=np.linalg.norm(tn,axis=1)[:,None]; nr=np.stack([tn[:,1],-tn[:,0],0*tn[:,0]],1); nr*=np.sign((nr*(u-[0,-.04,1.036])).sum(1))[:,None]
row=np.linspace(0,1,NR+1)**1.0; X=[]; RS=[]
def waves(n,sd):   # irregular even wave with n folds round the skirt
    q=np.random.default_rng(sd); w_=np.clip(1+.28*q.normal(size=n),.55,1.6); e=np.r_[0,np.cumsum(w_)]/w_.sum(); p_=np.interp(s,e,np.arange(n+1)); am=np.clip(1+.25*q.normal(size=n),.5,1.5); k=np.minimum(p_.astype(int),n-1); fr=p_-k; A_=am[k]*(1-fr)+am[(k+1)%n]*fr; return np.sin(2*np.pi*p_)*A_
w1,w2,w3=waves(46,8),waves(29,5),waves(19,12)
arc=lambda p:np.linalg.norm(np.roll(p,-1,0)-p,axis=1).sum()
for t in row:
    want=per*FULL*(1+FL*t); off=-.003+.062*sm(t/.26)+.085*t; a1=1-sm((t-.02)/.30); a3=sm((t-.30)/.6); a2=1-a1-a3; sh=w1*a1*.72+w2*max(a2,0)+w3*a3*1.25; lo,hi=0,.08
    for _ in range(30):
        am=(lo+hi)/2; p=u+nr*(off+am*.35+am*sh)[:,None]; lo,hi=(am,hi) if arc(p)<want else (lo,am)
    p[:,2]=1.0355-Lz*t*.975; X.append(p); rad=want/(2*np.pi); RS.append(np.stack([rad*np.sin(2*np.pi*s),-rad*np.cos(2*np.pi*s)-.04,1.0355-Lz*t+0*s],1))
    if t in(0,row[10],row[25],row[50],1): print('Q row %.2f fold depth mm %.1f off %.0f'%(t,am*1000,off*1000))
X=np.concatenate(X); RS=np.concatenate(RS); fcs=[(r*NC+i,(r+1)*NC+i,(r+1)*NC+(i+1)%NC,r*NC+(i+1)%NC) for r in range(NR) for i in range(NC)]
me=bpy.data.meshes.new('Skirt0'); me.from_pydata(X.tolist(),[],fcs); me.update(); K=O.new('Skirt0',me); S.collection.objects.link(K); me.shade_smooth(); pin=np.zeros(len(X)); pin[:NC]=1; pin[NC:2*NC]=.6; col.collision.thickness_outer=.006
P=sim(K,int(A[2]) if len(A)>2 and A[2].isdigit() else 90,RS,pin,vm=.000008*1.6,ten=20,shear=8,bend=float(next((x[4:] for x in A if x.startswith('bend')),.8)),air=4,quality=7,self='noself' not in A)
n=bake(K,P,'SkirtSim'); print('Q z hem',P[-NC:,2].min(),P[-NC:,2].max()); at=n.data.attributes.new('ring','INT','POINT'); at.data.foreach_set('value',np.repeat(np.arange(NR+1),NC).astype(np.int32)); n['NC']=NC; n['NR']=NR; n['per']=per; n['FULL']=FULL; n['Lz']=Lz
for o in('Col','Skirt0'): O.remove(O[o],do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True); print('Q saved')
