"""bodice.py: Blender -b --factory-startup -P bodice.py -- s40.blend OUT.blend : the outer cloth layer of the 1960s dress bodice (object Bodice) on the body.
Every point is a direction from a centre in the chest + a radius; the radius is a taut membrane that may not enter the body (so the cloth spans the bust)."""
import bpy,sys,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import delaunay_2d_cdt
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
F=O['FitBody']; g={x.index:x.name for x in F.vertex_groups}; V=[v.co.copy() for v in F.data.vertices]; VN=np.array([v.normal[:] for v in F.data.vertices])
ARM=('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'); arm=np.array([sum(x.weight for x in v.groups if any(k in g[x.group] for k in ARM)) for v in F.data.vertices])
T=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in F.data.polygons]); C=Vector((0,-.025,1.12))
def sk(o,mi=None): d=o.data; return BVHTree.FromPolygons([v.co for v in d.vertices],[tuple(p.vertices) for p in d.polygons if mi is None or p.material_index==mi])
TX=[T,sk(O['Body']),sk(O['FaceHead'],0)]   # the skin that is seen = body mesh + the neck part of the face mesh
def outer(d):
    r=None
    for k,t in enumerate(TX):
        h=t.ray_cast(C,Vector(d),.6)
        if h[0] and (k<1 or (r and h[3]<r[0]+.035)) and (r is None or h[3]>r[0]): r=(h[3],max(.80,abs(Vector(d).dot(h[1]))))
    return r
ZW=1.036; ZB=1.062
def ray(d): h=T.ray_cast(C,d,.5); return h
def hit_xz(x,z,front):   # body point seen from the front (or the back)
    h=T.ray_cast(Vector((x,-.6 if front else .6,z)),Vector((0,1 if front else -1,0))); return h[0]
def ridge(x):   # top of the shoulder
    b=max((h for h in (T.ray_cast(Vector((x,y,1.6)),Vector((0,0,-1)))[0] for y in np.linspace(-.03,.06,40)) if h),key=lambda h:h.z); return b
print('Q ridge',[tuple(round(c,3) for c in ridge(x)) for x in(.06,.08,.10,.12,.14)])
def crot():   # arm pit: from below the arm go up
    r=[]
    for y in np.linspace(-.05,.06,12):
        for x in np.linspace(.135,.18,10):
            h=T.ray_cast(Vector((x,y,1.05)),Vector((0,0,1)))
            if h[0] and h[0].z>1.12: r.append((round(h[0].z,3),round(x,3),round(y,3)))
    return sorted(r)[-6:],sorted(r)[:3]
print('Q pit',crot())
def spline(P,n=60,closed=False):   # Catmull-Rom, centripetal is not necessary: the points are even
    P=np.array(P,float); m=len(P); out=[]
    for i in range(m if closed else m-1):
        a,b,c,d=[P[(i+k)%m] if closed else P[min(max(i+k,0),m-1)] for k in(-1,0,1,2)]
        for t in np.linspace(0,1,n,endpoint=False): out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return np.array(out)
def res(P,s,closed):
    if closed: P=np.vstack([P,P[:1]])
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(round(L[-1]/s))); u=np.linspace(0,L[-1],n+1); Q=np.stack([np.interp(u,L,P[:,k]) for k in range(3)],1); return Q[:-1] if closed else Q
def smooth_closed(P,k):
    for _ in range(k): P=P*.5+.25*(np.roll(P,1,0)+np.roll(P,-1,0))
    return P
f=lambda x,z:np.array(hit_xz(x,z,True)); b=lambda x,z:np.array(hit_xz(x,z,False)); r_=lambda x:np.array(ridge(x)); mx=np.array([-1,1,1])
# neck line: soft sweetheart in front, wide straps, shallow square back
h=[f(.013,1.2175),f(.030,1.2290),f(.050,1.2370),f(.0690,1.2400),f(.0775,1.2480),f(.0790,1.264),f(.0800,1.290),f(.0800,1.315),r_(.0800),b(.0795,1.330),b(.0780,1.308),b(.0700,1.291),b(.050,1.2835),b(.025,1.281)]
neck=smooth_closed(res(spline([f(0,1.2110)]+h+[b(0,1.280)]+[p*mx for p in h[::-1]],closed=True),.002,True),7)
side=lambda y,z:np.array(T.ray_cast(Vector((0,y,z)),Vector((1,0,0)))[0])
ah=[r_(.1215),f(.1190,1.322),f(.1150,1.295),f(.1130,1.265),f(.1160,1.235),f(.1240,1.207),side(-.030,1.180),side(-.002,1.170),side(.028,1.176),b(.133,1.203),b(.1240,1.235),b(.1190,1.265),b(.1185,1.295),b(.1205,1.325)]
armh=smooth_closed(res(spline(ah,closed=True),.002,True),14); print('Q armhole length',np.linalg.norm(armh-np.roll(armh,1,0),axis=1).sum(),'neck',np.linalg.norm(neck-np.roll(neck,1,0),axis=1).sum())
def polar(z,n=720): return np.array([T.ray_cast(Vector((0,-.035,z)),Vector((math.sin(a),-math.cos(a),0)))[0][:] for a in np.linspace(0,2*math.pi,n,endpoint=False)])
waist=polar(ZW)
c_=np.array(C); toC=lambda P:(lambda d:(lambda rho,phi:np.stack([rho*np.cos(phi),rho*np.sin(phi)],1))(np.arccos(d[:,2].clip(-1,1)),np.arctan2(d[:,1],d[:,0])))((P-c_)/np.linalg.norm(P-c_,axis=1)[:,None])
def fromC(q): rho=np.linalg.norm(q,axis=1); ph=np.arctan2(q[:,1],q[:,0]); return np.stack([np.sin(rho)*np.cos(ph),np.sin(rho)*np.sin(ph),np.cos(rho)],1)
def onbody(D): 
    o=[]
    for d in D:
        h=T.ray_cast(C,Vector(d),.6); o.append(h[2] or .15) if False else o.append(h[3] if h[0] else np.nan)
    return np.array(o)
def inpoly(q,P):
    x,y=q[:,0],q[:,1]; c=np.zeros(len(q),bool); a=P; b_=np.roll(P,-1,0)
    for (x1,y1),(x2,y2) in zip(a,b_):
        if y1==y2: continue
        m=((y1>y)!=(y2>y)); c^=m&(x<(x2-x1)*(y-y1)/(y2-y1)+x1)
    return c
S=.0036; pts=[]; edges=[]; tag=[]
def add(P,t,closed=None):
    i=len(pts); pts.extend(P); tag.extend([t]*len(P))
    if closed is not None: edges.extend([(i+k,i+k+1) for k in range(len(P)-1)]+([(i+len(P)-1,i)] if closed else []))
    return range(i,i+len(P))
loops={}; RING=(.0014,.0030,.0048,.0066,.0090)
def ringed(P,name,t,rings=RING):
    P=res(P,.0030,True); loops[name]=add(P,t,True); cen=P.mean(0)
    n=np.array([T.find_nearest(Vector(p))[1][:] for p in P]); tan=np.roll(P,-1,0)-np.roll(P,1,0); w=np.cross(n,tan); w/=np.linalg.norm(w,axis=1)[:,None]
    q0,q1=toC(P),toC(P+w*.003); ins=inpoly(q1,q0).mean()>.5   # for holes the cloth is outside of the loop, for the waist inside
    if (name=='waist')!=ins: w=-w
    for _ in range(6): w=w*.5+.25*(np.roll(w,1,0)+np.roll(w,-1,0)); w/=np.linalg.norm(w,axis=1)[:,None]
    for r in rings: add(P+w*r,0)
    return P
ringed(neck,'neck',1); ringed(armh,'armL',2); ringed((armh*mx)[::-1],'armR',3); ringed(waist,'waist',4)
band=res(polar(ZB),.0036,True); add(band,5,True)
for dz in(-.0035,-.0016,.0016,.0035): add(res(polar(ZB+dz),.0036,True),0)
seams=[]
def seam(P,t,rows=(.0016,.0036),kind=1.):
    P=res(np.array(P),.0036,False); add(P,t,False); seams.append((P,kind)); n=np.array([T.find_nearest(Vector(p))[1][:] for p in P]); w=np.cross(n,np.gradient(P,axis=0)); w/=np.linalg.norm(w,axis=1)[:,None]
    for r in rows:
        for s in(1,-1): add(P[2:-2]+s*r*w[2:-2],0)
for s in(1,-1):
    m=np.array([s,1,1])
    seam([f(x,z)*m for x,z in zip(np.linspace(.050,.0660,40),np.linspace(ZB+.004,1.158,40))],6)                       # front waist dart, stops below the bust point
    seam([b(x,z)*m for x,z in zip(np.linspace(.050,.0600,40),np.linspace(ZB+.004,1.185,40))],6)                       # back waist dart
    sd=[side(y,z)*m for y,z in zip(np.linspace(-.024,-.004,40),np.linspace(ZB+.004,1.160,40))]; seam(sd,7,kind=.8)   # side seam
    rr=[np.array(ridge(x))*m for x in np.linspace(.0905,.1115,14)]; seam(rr,8,rows=(.0018,),kind=.6)
seam([b(0,z) for z in np.linspace(ZB+.004,1.270,60)],9,kind=.8)
fixed=len(pts); Q=toC(np.array(pts)); LP={k:Q[list(v)] for k,v in loops.items()}
rng=np.random.default_rng(3); M=260000; lo,hi=Q.min(0),Q.max(0); cand=rng.random((M,2))*(hi-lo)+lo
ok=inpoly(cand,LP['waist'])&~inpoly(cand,LP['neck'])&~inpoly(cand,LP['armL'])&~inpoly(cand,LP['armR']); cand=cand[ok]; d=fromC(cand); R=onbody(d); ok=~np.isnan(R); cand,d,R=cand[ok],d[ok],R[ok]; P3=c_+d*R[:,None]
G={}; key=lambda p:tuple((p//S).astype(int))
for p in np.array(pts): G.setdefault(key(p),[]).append(p)
keep=[]
for i,p in enumerate(P3):
    k=key(p); near=False
    for a in range(-1,2):
        for bb in range(-1,2):
            for e in range(-1,2):
                for q in G.get((k[0]+a,k[1]+bb,k[2]+e),()):
                    if (p[0]-q[0])**2+(p[1]-q[1])**2+(p[2]-q[2])**2<(S*.86)**2: near=True; break
                if near: break
            if near: break
        if near: break
    if not near: G.setdefault(k,[]).append(p); keep.append(i)
Q=np.vstack([Q,cand[keep]]); tag=np.array(tag+[0]*len(keep)); print('Q points',len(Q),'fixed',fixed,'candidates',len(cand))
def tri(Q,E):
    v,e,fc,ov,oe,of=delaunay_2d_cdt([Vector(q) for q in Q],E,[],0,1e-7); return np.array([q[:] for q in v]),np.array([tuple(x) for x in fc if len(x)==3]),ov
def clip(Q,fc):
    m=Q[fc].mean(1); k=inpoly(m,LP['waist'])&~inpoly(m,LP['neck'])&~inpoly(m,LP['armL'])&~inpoly(m,LP['armR']); return fc[k]
for it in range(12):
    q2,fc,ov=tri(Q,edges); assert len(q2)==len(Q) or it==0,(len(q2),len(Q))
    if len(q2)!=len(Q):   # points that came together
        first={}; 
        for i,o in enumerate(ov): first[i]=o[0]
        mp={}; 
        for i,o in enumerate(ov):
            for k in o: mp[k]=i
        tag=np.array([max(tag[list(o)]) if len(o) else 0 for o in ov]); edges=list({tuple(sorted((mp[a],mp[c]))) for a,c in edges if mp[a]!=mp[c]}); loops={k:[mp[i] for i in v] for k,v in loops.items()}; free=np.array([all(k>=fixed for k in o) and len(o)>0 for o in ov]); Q=q2; continue
    fc=clip(Q,fc)
    if it==0: free=np.arange(len(Q))>=fixed
    if it==11: break
    d=fromC(Q); rb=onbody(d); rb=np.where(np.isnan(rb),.14,rb); P=c_+d*rb[:,None]; w=np.zeros(len(Q)); s=np.zeros((len(Q),2))   # even out the free points
    for a,b2 in((0,1),(1,2),(2,0)):
        for i,j in((a,b2),(b2,a)): L=np.linalg.norm(P[fc[:,i]]-P[fc[:,j]],axis=1); np.add.at(s,fc[:,i],Q[fc[:,j]]*L[:,None]); np.add.at(w,fc[:,i],L)
    w[w==0]=1; new=s/w[:,None]; Q=np.where(free[:,None]&(w>0)[:,None],Q*.4+new*.6,Q)
used=np.unique(fc); mp=-np.ones(len(Q),int); mp[used]=np.arange(len(used)); Q,tag=Q[used],tag[used]; fc=mp[fc]; loops={k:[mp[i] for i in v] for k,v in loops.items()}; print('Q mesh',len(Q),len(fc),'loops ok',[min(v) for v in loops.values()])
# --- taut membrane over the body
D=fromC(Q); H=[outer(d) for d in D]; rb=np.array([h[0] if h else np.nan for h in H]); cs=np.array([h[1] if h else 1 for h in H]); print('Q no hit',np.isnan(rb).sum()); rb=np.where(np.isnan(rb),np.nanmedian(rb),rb)
z=(c_+D*rb[:,None])[:,2]; E=np.unique(np.sort(np.vstack([fc[:,[0,1]],fc[:,[1,2]],fc[:,[2,0]]]),1),axis=0); deg=np.bincount(E.ravel(),minlength=len(Q)); BL=np.full(len(Q),-1)
def dist(ids): 
    k=KDTree(len(ids)); P=c_+D*rb[:,None]; [k.insert(P[i],n) for n,i in enumerate(ids)]; k.balance(); return np.array([k.find(p)[2] for p in P])
dn,da,dw=dist(loops['neck']),np.minimum(dist(loops['armL']),dist(loops['armR'])),dist(loops['waist'])
sm=lambda x:x*x*(3-2*x); base=.0056-.0011*(1-sm((np.minimum(dn,da)/.02).clip(0,1)))+.0014*sm((z-1.29)/.03 if False else ((z-1.29)/.03).clip(0,1)); pk=c_+D*rb[:,None]; base=base+.0062*np.maximum(*[np.exp(-(((pk-[q*.082,.020,1.352])/[.022,.034,.034])**2).sum(1)) for q in(1,-1)])   # her final face mesh is a little higher here than the mesh in s40.blend
r0=rb+base/cs; r=r0.copy(); bd=np.zeros(len(Q),bool); nx={}
for v in loops.values():
    for k,i in enumerate(v): bd[i]=True; nx[i]=(v[k-1],v[(k+1)%len(v)])
bi=np.array(list(nx)); bj=np.array([nx[i] for i in bi]); eb=bd[E[:,0]]|bd[E[:,1]]
EK={(int(a),int(b)):i for i,(a,b) in enumerate(E)}; TE=np.array([[EK[tuple(sorted((int(t[k]),int(t[(k+1)%3]))))] for k in range(3)] for t in fc]); W=ws=None
def weights(r):   # cotangent weights: a flat piece of cloth has no force, also where the points are uneven
    global W,ws; P=c_+D*r[:,None]; W=np.zeros(len(E))
    for k in range(3):
        a,b,o_=P[fc[:,k]],P[fc[:,(k+1)%3]],P[fc[:,(k+2)%3]]; u,v=a-o_,b-o_; np.add.at(W,TE[:,k],(u*v).sum(1)/np.maximum(np.linalg.norm(np.cross(u,v),axis=1),1e-9))
    W=np.clip(W,.02,20); ws=np.bincount(E[:,0],W,len(Q))+np.bincount(E[:,1],W,len(Q))
weights(rb)
def avg(x): s=np.zeros_like(x); np.add.at(s,E[:,0],(x[E[:,1]].T*W).T); np.add.at(s,E[:,1],(x[E[:,0]].T*W).T); return (s.T/ws).T
def step(r,k): P=c_+D*r[:,None]; m=avg(P); l0,l1=[1/np.maximum(np.linalg.norm(P[bj[:,k]]-P[bi],axis=1),1e-4)[:,None] for k in(0,1)]; m[bi]=(P[bj[:,0]]*l0+P[bj[:,1]]*l1)/(l0+l1); return r+k*(((m-c_)*D).sum(1)-r)
r0s=r0.copy()
for _ in range(80): r0s=step(r0s,.6)
r0=r0s+np.maximum(0,avg(np.maximum(0,r0-r0s)))*.7; r=r0.copy(); hard=rb+.0024/cs
cap=.005+.028*sm((np.minimum(dn,da)/.05).clip(0,1))   # the edges lie on the skin, the middle spans the bust
for it in range(900):
    if it%60==0: weights(r)
    r=np.maximum(r0,step(r,.75)); r=np.minimum(r,r0+cap)
lo_=np.maximum(hard,r0-.004)
weights(r)
for it in range(60):   # soften where the cloth leaves the skin
    a=step(r,.6); r=np.maximum(lo_,step(a,-.62))
for it in range(6): r=np.maximum(lo_,step(r,.5))
P=c_+D*r[:,None]; zb=(c_+D*rb[:,None])[:,2]; P[:,2]+=(zb-P[:,2])*sm((1-dw/.07).clip(0,1)); print('Q gap to body mm: mean %.1f p95 %.1f max %.1f'%tuple(1000*x for x in((r-rb).mean(),np.percentile(r-rb,95),(r-rb).max())))
me=bpy.data.meshes.new('Bodice'); me.from_pydata([tuple(p) for p in P],[],[tuple(int(i) for i in t) for t in fc]); me.update()
N=np.array([v.normal[:] for v in me.vertices]); 
if (N*D).sum(1).mean()<0: me.flip_normals()
o=O.new('Bodice',me); bpy.context.scene.collection.objects.link(o); me.shade_smooth()
a=me.attributes.new('tag','INT','POINT'); a.data.foreach_set('value',tag.astype(np.int32)); a=me.attributes.new('rb','FLOAT','POINT'); a.data.foreach_set('value',rb.astype(np.float32))
for k,v in loops.items(): a=me.attributes.new('loop_'+k,'INT','POINT'); q=np.full(len(Q),-1,np.int32); q[list(v)]=np.arange(len(v)); a.data.foreach_set('value',q)
a=me.attributes.new('dseam','FLOAT','POINT'); SP=np.vstack([p for p,k in seams]); SK=np.concatenate([np.full(len(p),k)*np.minimum(1,np.minimum(np.arange(len(p)),np.arange(len(p))[::-1]+3)/8) for p,k in seams]); kd=KDTree(len(SP)); [kd.insert(p,i) for i,p in enumerate(SP)]; kd.balance()
B=c_+D*rb[:,None]; q=[kd.find(p) for p in B]; a.data.foreach_set('value',np.array([x[2] for x in q],np.float32)); a=me.attributes.new('kseam','FLOAT','POINT'); a.data.foreach_set('value',np.array([SK[x[1]] for x in q],np.float32))
bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True); print('Q saved')
