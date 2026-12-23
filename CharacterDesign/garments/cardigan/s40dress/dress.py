"""dress.py: Blender -b --factory-startup -P dress.py -- BODICE.blend OUT.blend : seams, soft folds, turned edges, gathered skirt, UV in metres, skin weights -> object Maria_Dress (slot M_dress)."""
import bpy,bmesh,sys,math,json,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; S=bpy.context.scene
sm=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1)); B=O['Bodice']; me=B.data; at=lambda n:np.array([x.value for x in me.attributes[n].data]); ZW,ZB=1.036,1.062
P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices]); T=np.array([tuple(p.vertices) for p in me.polygons]); lp={}
for k in('neck','armL','armR','waist'): a=at('loop_'+k); ix=np.nonzero(a>=0)[0]; lp[k]=ix[np.argsort(a[ix])]
def dto(Q): k=KDTree(len(Q)); [k.insert(p,i) for i,p in enumerate(Q)]; k.balance(); f=[k.find(p) for p in P]; return np.array([x[2] for x in f]),np.array([x[1] for x in f])
dn,da,dw=dto(P[lp['neck']])[0],np.minimum(dto(P[lp['armL']])[0],dto(P[lp['armR']])[0]),dto(P[lp['waist']])[0]; de=np.minimum(dn,da); ds,ks=at('dseam'),at('kseam'); z,x=P[:,2],P[:,0]
G=lambda d,w:np.exp(-(d/w)**2); rng=np.random.default_rng(5); off=np.zeros(len(P))
# seams: a thin valley with a small swell at both sides, a little uneven (puckers)
hx=np.sin(z*2*np.pi/.0135+1.3*np.sin(z*55)+6*x); off+=ks*(-.0011*G(ds,.0014)+.00038*G(ds-.0046,.003)*(1+.8*hx)); zd=z-ZB; th=np.arctan2(x,-(P[:,1]+.035)); hw=np.sin(th*41+1.7*np.sin(th*9)); hw2=np.sin(th*67+1.1*np.sin(th*7))
off+=-.0011*G(zd,.0014)+.0004*G(zd-.005,.0038)*(1+1.1*hw)+.00025*G(zd+.005,.004); off+=.0005*sm((ZB-z)/.004)
off+=-.00055*G(de-.0062,.0010)+.00030*G(de-.0030,.0020)   # stitched facing at the neck line and the arm holes
# soft folds: tension from the bust to the waist and to the arm hole, slack above the waist band
def fold(a,b,amp,w,front,bow=0.):
    a,b=np.array(a),np.array(b); u=P[:,[0,2]]; d=b-a; L=np.linalg.norm(d); d/=L; q=u-a; t=(q@d)/L; s=q@np.array([-d[1],d[0]])-bow*np.sin(np.pi*np.clip(t,0,1)); wt=w*(.65+.7*np.clip(t,0,1)); m=sm(t/.35)*sm((1.-t)/.35)*((P[:,1]<-.02) if front else (P[:,1]>.0)); return amp*m*(G(s,wt)-.45*G(s-1.7*wt,wt)-.45*G(s+1.7*wt,wt))
fl=[]
for s in(1,-1):
    j=lambda:rng.normal()*.003; k=lambda:1+.25*rng.normal()
    fl+=[((s*.122,1.214+j()),(s*.070,1.196+j()),.0013*k(),.0055,1,s*.004),((s*.128,1.196+j()),(s*.080,1.178+j()),.0012*k(),.0060,1,s*.003),   # arm hole to bust
         ((s*.074,1.262+j()),(s*.078,1.212+j()),.0010*k(),.0060,1,0),
         ((s*.066,1.150+j()),(s*.112,1.092+j()),.0016*k(),.0070,1,.004*s),((s*.052,1.140+j()),(s*.100,1.070+j()),.0014*k(),.0065,1,.005*s),((s*.050,1.128+j()),(s*.012,1.074+j()),.0013*k(),.0070,1,-.003*s),
         ((s*.130,1.110+j()),(s*.085,1.082+j()),.0014*k(),.0055,1,0),((s*.128,1.092+j()),(s*.060,1.072+j()),.0012*k(),.0050,1,0),((s*.030,1.088+j()),(s*-.020,1.080+j()),.0010*k(),.0050,1,0),
         ((s*.120,1.200+j()),(s*.050,1.170+j()),.0013*k(),.0080,0,0),((s*.125,1.105+j()),(s*.055,1.080+j()),.0015*k(),.0065,0,0),((s*.110,1.085+j()),(s*.020,1.074+j()),.0012*k(),.0055,0,0),((s*.095,1.250+j()),(s*.060,1.170+j()),.0010*k(),.0080,0,0)]
F=sum(fold(*q) for q in fl); F+=.00055*np.sin(x*48+2.2*np.sin(z*31)+z*30)*np.sin(z*57+1.7*np.sin(x*37))*1.0; F=F*1.8; F*=sm((de-.004)/.018)*sm((z-ZB-.002)/.012); off+=F
P1=P+N*off[:,None]
# --- turned edges: the cloth goes round the edge and 12 mm back inside
tree=BVHTree.FromPolygons([tuple(p) for p in P1],[tuple(int(i) for i in t) for t in T]); V=[P1]; nv=len(P1); FC=[]; UVq=[]
own={}
for f,t in enumerate(T):
    for k in range(3): own[(int(t[k]),int(t[(k+1)%3]))]=f
strips=[]
for k,l in lp.items():
    L=[int(i) for i in l]; 
    if (L[0],L[1]) not in own: L=L[::-1]
    p=P1[L]; tg=np.roll(p,-1,0)-np.roll(p,1,0); tg/=np.linalg.norm(tg,axis=1)[:,None]; n=N[L]; w=np.cross(n,tg); w/=np.linalg.norm(w,axis=1)[:,None]   # w goes into the cloth (left of the edge)
    rows=[p-w*.0004-n*.0005,p-w*.0002-n*.0012,p+w*.0006-n*.0017]; 
    for d in(.0035,.0075,.0125):
        q=[]
        for a,b in zip(p+w*d,n): c,m,_,_=tree.find_nearest(Vector(a)); q.append(np.array(c)-(np.array(m) if np.dot(m,b)>0 else -np.array(m))*.0018)
        q=np.array(q)
        for _ in range(3): q=q*.5+.25*(np.roll(q,1,0)+np.roll(q,-1,0))
        rows.append(q)
    ids=[np.array(L)]; ds_=[0,.0006,.0014,.0024,.0055,.0095,.0145]
    for r in rows: ids.append(np.arange(nv,nv+len(L))); V.append(r); nv+=len(L)
    strips.append((L,ids,ds_))
Pb=np.concatenate(V)
# --- unwrap: front and back piece, cut at the side seams and the shoulder seams
m2=bpy.data.meshes.new('u'); m2.from_pydata([tuple(p) for p in P],[],[tuple(int(i) for i in t) for t in T]); U=O.new('u',m2); S.collection.objects.link(U); c=P[T].mean(1)
ys=np.where(c[:,2]>1.24,.019,np.interp(c[:,2],[1.036,ZB+.004,1.160,1.18],[-.0275,-.024,-.004,-.001])); front=c[:,1]<ys; bm=bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table()
for e in bm.edges:
    if len(e.link_faces)==2 and front[e.link_faces[0].index]!=front[e.link_faces[1].index]: e.seam=True
bm.to_mesh(m2); bm.free(); bpy.context.view_layer.objects.active=U; [o.select_set(o==U) for o in O]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=60,margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
uv=np.array([l.uv[:] for l in U.data.uv_layers[0].data]).reshape(-1,3,2); a3=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)/2
for ch in(front,~front):
    q=uv[ch]; t=T[ch]; e1,e2=q[:,1]-q[:,0],q[:,2]-q[:,0]; ar=(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2; q=q*math.sqrt(a3[ch].sum()/abs(ar.sum()))
    if ar.sum()<0: q=q*[-1,1]
    X=P[t].reshape(-1,3); Y=q.reshape(-1,2); mid=abs(X[:,0])<.05; g=np.linalg.lstsq(np.c_[X[mid][:,[0,2]],np.ones(mid.sum())],Y[mid],rcond=None)[0]; an=math.atan2(g[1,0],g[1,1]); R=np.array([[math.cos(an),math.sin(an)],[-math.sin(an),math.cos(an)]]); q=q@R
    q-=q.reshape(-1,2)[np.argmin(np.linalg.norm(X-[0,-.14 if ch is front else .08,1.036],axis=1))]; uv[ch]=q+([.07,.11] if ch is front else [.21,.04])
def stretch(P_,T_,uv_):
    e=np.concatenate([np.linalg.norm(uv_[:,(k+1)%3]-uv_[:,k],axis=1)/np.maximum(np.linalg.norm(P_[T_[:,(k+1)%3]]-P_[T_[:,k]],axis=1),1e-6) for k in range(3)]); return np.percentile(e,[1,10,50,90,99]).round(3)
print('Q bodice UV per metre p1 10 50 90 99',stretch(P,T,uv)); O.remove(U)
faces=[tuple(int(i) for i in t) for t in T]; uvs=[[tuple(q) for q in t] for t in uv]
for L,ids,dd in strips:
    n=len(L); acc=0
    for i in range(n):
        j=(i+1)%n; f=own[(L[i],L[j])]; t=list(T[f]); ui,uj=uv[f][t.index(L[i])],uv[f][t.index(L[j])]; e=uj-ui; o_=np.array([e[1],-e[0]]); o_/=np.linalg.norm(o_)+1e-9; 
        for r in range(len(ids)-1): faces.append((int(ids[r][j]),int(ids[r][i]),int(ids[r+1][i]),int(ids[r+1][j]))); uvs.append([tuple(uj+o_*dd[r]),tuple(ui+o_*dd[r]),tuple(ui+o_*dd[r+1]),tuple(uj+o_*dd[r+1])])
nb=len(Pb)
# --- skirt: gathered on the waist seam; each row has the length of the flat cloth, so the depth of the folds follows from the shape
W=P1[lp['waist']]; a0=np.arctan2(W[:,0],-(W[:,1]+.04)); W=W[np.argsort(a0)]; Wc=np.vstack([W,W[:1]]); LL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Wc,axis=0),axis=1))]; per=LL[-1]
NC=512; Lz=.665; FULL,FL=1.85,.45; s=np.linspace(0,1,NC,endpoint=False); u=np.array([[np.interp(q*per,LL,Wc[:,k]) for k in range(3)] for q in s]); 
def circ(a,k):
    for _ in range(k): a=a*.5+.25*(np.roll(a,1,0)+np.roll(a,-1,0))
    return a
tn=circ(np.roll(u,-1,0)-np.roll(u,1,0),30); tn/=np.linalg.norm(tn,axis=1)[:,None]; nr=np.stack([tn[:,1],-tn[:,0],0*s],1); nr*=np.sign((nr*(u-[0,-.04,ZW])).sum(1))[:,None]
FB=O['FitBody']; g={q.index:q.name for q in FB.vertex_groups}; ARM=('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'); arm=np.array([sum(q.weight for q in v.groups if any(k in g[q.group] for k in ARM)) for v in FB.data.vertices]); BV=np.array([v.co[:] for v in FB.data.vertices]); BF=np.array([tuple(p.vertices) for p in FB.data.polygons]); bt=BVHTree.FromPolygons([tuple(p) for p in BV],[tuple(int(i) for i in f) for f in BF if arm[f].max()<.6 and abs(BV[f][:,0]).max()<.215])
tr=np.r_[-.006,-.003,0,.003,.007,.012,.018,np.linspace(.026,1,74)]; ZR=ZW-Lz*tr; bz=np.linspace(0,.55,45); need=np.zeros((45,NC))
for i,t in enumerate(bz):
    zz=ZW-Lz*t
    for j in range(NC):
        o_=Vector((*(u[j,:2]+nr[j,:2]*.35),zz)); h=bt.ray_cast(o_,Vector(-nr[j]),.35); need[i,j]=(.35-h[3]+.007) if h[0] else 0
need=np.maximum(need,0); need=np.array([circ(q,120) for q in need])+.003
prof=np.zeros((len(tr),NC))   # smallest line that goes from the waist over the hips and does not come back in
for j in range(0,NC):
    sl=np.max(need[1:,j]/bz[1:]); y=0.
    sl_=np.array([np.max(np.maximum(need[bz>=max(b,.02),j],0)/bz[bz>=max(b,.02)]) if (bz>=max(b,.02)).any() else 0 for b in bz]); q=np.maximum.accumulate(np.minimum.accumulate(sl_)*bz); prof[:,j]=np.interp(np.clip(tr,0,1),bz,q)
prof=np.array([circ(q,200) for q in prof]); 
for _ in range(14): prof[1:-1]=prof[1:-1]*.5+.25*(prof[2:]+prof[:-2])
prof+=(.008*sm(tr/.10)+.060*np.clip(tr,0,1))[:,None]; print('Q hip offset mm t=.3',(prof[np.argmin(abs(tr-.3))].min()*1000).round(),(prof[np.argmin(abs(tr-.3))].max()*1000).round())
def waves(n,sd,sh):
    q=np.random.default_rng(sd); w_=np.clip(1+.30*q.normal(size=n),.55,1.65); e=np.r_[0,np.cumsum(w_)]/w_.sum(); am=np.clip(1+.28*q.normal(size=n),.45,1.6); p_=np.interp((s+sh)%1,e,np.arange(n+1)); k=np.minimum(p_.astype(int),n-1); fr=p_-k; c_=np.sin(2*np.pi*fr); return (c_+.18*np.cos(4*np.pi*fr))*(am[k]*(1-fr)+am[(k+1)%n]*fr)
r8=np.random.default_rng(21); nzs=lambda k:circ(r8.normal(size=NC),k); q=nzs(250); q/=abs(q).max(); q2=nzs(900); q2/=abs(q2).max(); arc=lambda p:np.linalg.norm(np.roll(p,-1,0)-p,axis=1); SK=[]
for i,t in enumerate(tr):
    tt=max(t,0); want=per*FULL*(1+FL*tt); fade=.20+.13*q; a1=1-sm((tt-.02)/fade); a3=sm((tt-.34)/(.45+.15*q2)); a2=np.clip(1-a1-a3,0,1); m_=.004*math.sin(tt*5.1)+.003*tt; sh=waves(50,8,m_*.6)*a1*.75+waves(31,5,m_)*a2+waves(21,12,-m_)*a3*1.3; lo,hi=0,.09
    for _ in range(30):
        am=(lo+hi)/2; p=u+nr*(prof[i]+am*.30+am*sh)[:,None]; lo,hi=(am,hi) if arc(p).sum()<want else (lo,am)
    k=.14+.86*sm((tt-.000)/.028); am*=k; p=u+nr*(prof[i]-.0024*(1-sm(tt/.012))+am*(.34+sh))[:,None]; p[:,2]=ZW-Lz*t+.0022*q2*tt; SK.append(p)
    if i in(3,6,20,45,len(tr)-1): print('Q row %.3f fold depth mm %.1f'%(t,am*1000))
SK=np.array(SK); NR=len(tr)
for _ in range(2): SK[4:-1]=SK[4:-1]*.6+.2*(SK[5:]+SK[3:-2])
hem=[SK[-1]-nr*.0012+[0,0,-.0006],SK[-1]-nr*.0024+[0,0,.0006],SK[-3]-nr*.0026,SK[-5]-nr*.0026]; SKa=np.concatenate([SK,np.array(hem)]); 
rowlen=np.array([arc(p) for p in SK]); cum=np.concatenate([np.zeros((NR,1)),np.cumsum(rowlen,1)],1); scale=np.array([per*FULL*(1+FL*max(t,0)) for t in tr])/cum[:,-1]; cum*=scale[:,None]   # the pressed gathers under the band keep the cloth length
vl=np.zeros((NR,NC)); vl[1:]=np.cumsum(np.array([circ(q,60) for q in np.linalg.norm(np.diff(SK,axis=0),axis=2)]),0); vh=[vl[-1]+.001,vl[-1]+.002,vl[-1]+.010,vl[-1]+.020]; vl=np.concatenate([vl,np.array(vh)]); cum=np.concatenate([cum,np.repeat(cum[-1:],4,0)]); PN=8; w_=NC//PN; jit=r8.random((PN,2))*.30
for i in range(len(SKa)-1):
    for j in range(NC):
        j2=(j+1)%NC; pn=j//w_; mc=pn*w_+w_//2; uvf=lambda a,b:(cum[a,b]-cum[a,mc]+jit[pn,0],.6-vl[a,b%NC]+jit[pn,1]*.0+pn*.113); faces.append((nb+i*NC+j,nb+(i+1)*NC+j,nb+(i+1)*NC+j2,nb+i*NC+j2)); uvs.append([uvf(i,j),uvf(i+1,j),uvf(i+1,j+1),uvf(i,j+1)])
Pa=np.concatenate([Pb,SKa.reshape(-1,3)]); m=bpy.data.meshes.new('Maria_Dress'); m.from_pydata([tuple(p) for p in Pa],[],faces); D=O.new('Maria_Dress',m); S.collection.objects.link(D); mt=bpy.data.materials.new('M_dress'); m.materials.append(mt); l=m.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array([c for f in uvs for q in f for c in q],np.float32)); m.shade_smooth(); m.update(); m.validate(verbose=True)
TS=np.array([[f[0],f[1],f[2]] for f in faces[-(len(SKa)-1)*NC:]][NC*8:NC*(NR-2)]); US=np.array([[f[0],f[1],f[2]] for f in uvs[-(len(SKa)-1)*NC:]][NC*8:NC*(NR-2)]); print('Q skirt UV per metre',stretch(Pa,TS,US))
# --- skin weights from the nearest body skin, without the arms, made even; skirt = waist -> pelvis -> thighs
names=[q.name for q in FB.vertex_groups]; names+=[n for n in('pelvis','thigh_l','thigh_r') if n not in names]; gi={n:i for i,n in enumerate(names)}; WB=np.zeros((len(BV),len(names)))
for v in FB.data.vertices:
    for q in v.groups: WB[v.index,q.group]=q.weight
isarm=np.array([any(k in n for k in ARM) for n in names]); WB[:,isarm]=0; WB/=np.maximum(WB.sum(1),1e-9)[:,None]; okf=[f for f in BF if arm[f].max()<.45]; bt2=BVHTree.FromPolygons([tuple(p) for p in BV],[tuple(int(i) for i in f) for f in okf]); w=np.zeros((len(Pa),len(names)))
for i in range(nb):
    c,_,f,_=bt2.find_nearest(Vector(Pa[i])); t=okf[f]; d=1/(np.linalg.norm(BV[t]-np.array(c),axis=1)+1e-4); w[i]=(WB[t]*d[:,None]).sum(0)/d.sum()
E=np.array([e.vertices[:] for e in m.edges]); Eb=E[(E<nb).all(1)]; dg=np.maximum(np.bincount(Eb.ravel(),minlength=len(Pa)),1)[:,None]
for _ in range(25): q=np.zeros_like(w); np.add.at(q,Eb[:,0],w[Eb[:,1]]); np.add.at(q,Eb[:,1],w[Eb[:,0]]); w[:nb]=(w*.4+.6*q/dg)[:nb]
wi=lp['waist']; kd=KDTree(len(wi)); [kd.insert(P1[i],k) for k,i in enumerate(wi)]; kd.balance(); wt=np.array([w[wi[[k for _,k,_ in kd.find_n(Vector(p),9)]]].mean(0) for p in SK[2]]); base=np.zeros((NC,len(names))); base[:,gi['pelvis']]=1; tt=np.r_[tr,1,1,.99,.98]
for i in range(len(SKa)):
    t=max(tt[i],0); a=(1-sm(t/.16)); q=wt*a+base*(1-a); th_=.62*sm((t-.10)/.75); xs=SKa[i][:,0]; L_=sm((xs+.07)/.14); q*=(1-th_); q[:,gi['thigh_l']]+=th_*L_; q[:,gi['thigh_r']]+=th_*(1-L_); w[nb+i*NC:nb+(i+1)*NC]=q
ix=np.argsort(-w,axis=1)[:,:8]; vg={}
for i in range(len(Pa)):
    q=w[i,ix[i]]; q[q<.004]=0; q/=q.sum()
    for k,v in zip(ix[i],q):
        if v>0: vg.setdefault(k,[]).append((i,v))
for k in sorted(vg):
    G_=D.vertex_groups.new(name=names[k]); [G_.add([i],float(v),'REPLACE') for i,v in vg[k]]
print('Q bones',[names[k] for k in sorted(vg)]); root=O['root']; D.parent=root; md=D.modifiers.new('Armature','ARMATURE'); md.object=root; S['rep']=.30
# --- distance to the skin that is seen
C=Vector((0,-.025,1.12)); ob=lambda n,mi=None:BVHTree.FromPolygons([v.co for v in O[n].data.vertices],[tuple(p.vertices) for p in O[n].data.polygons if mi is None or p.material_index==mi]); tx=[ob('Body'),ob('FaceHead',0)]; mn=np.full(len(Pa),9.)
F6=np.array(json.load(open('/path/to/CharacterDesign/_tools/F6.json'))['Face'])*[.01,-.01,.01]; F6=F6[(F6[:,2]<1.37)]
for i in range(len(Pa)):   # bodice: along the ray from the chest; skirt: along the horizontal
    p=Vector(Pa[i]); c=C if i<nb else Vector((0,-.03,p.z)); 
    if i>=nb and p.z<.80: continue
    d=(p-c).normalized(); h=tx[0].ray_cast(c,d,.5); h2=tx[1].ray_cast(c,d,.5) if i<nb else (None,)
    r_=max([q[3] for q in(h,h2) if q[0]]+[0]); mn[i]=((p-c).length-r_)*(abs(d.dot(h[1])) if h[0] else 1)
mn=np.array(mn); print('Q nearest skin mm bodice min %.2f, skirt min %.2f, points inside %d'%(mn[:nb].min()*1000,mn[nb:].min()*1000,(mn<0).sum())); bad=np.nonzero(mn<.0008)[0]; print('Q close',len(bad),'z',Pa[bad][:,2].min() if len(bad) else 0,Pa[bad[:6]].round(3).tolist())
dt=BVHTree.FromPolygons([tuple(p) for p in P1],[tuple(int(i) for i in t) for t in T]); q=[((Vector(p)-h[0]).dot(h[1]),tuple(p.round(3))) for p in F6 for h in [dt.find_nearest(Vector(p),.02)] if h[0]]; q=[a for a in q if .084<abs(a[1][0])<.117 and -.05<a[1][1]<.09]; print('Q real face mesh above the cloth (mm)',sorted([(round(a*1000,1),b) for a,b in q])[-5:])
O.remove(B); me.use_fake_user=True; print('Q verts',len(Pa),'faces',len(faces)); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
