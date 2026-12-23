"""vneck.py -- IN.blend OUT.blend [key=val] : one continuous front band for the cardigan, as on a real one (reference: Astra Study 12b, "A continuous button band").
The band starts at the hem on her right front, goes up, forms the V, goes round the neck, comes down her left front and ends under the first band. IN = after neck82.py"""
import bpy,sys,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from collections import defaultdict
A_=sys.argv[sys.argv.index('--')+1:]; opt=dict(a.split('=') for a in A_[2:]); g=lambda k,d: float(opt.get(k,d))
bpy.ops.wm.open_mainfile(filepath=A_[0],load_ui=False); O=bpy.data.objects; S=bpy.context.scene
o=O['Maria_Cardigan']; me=o.data; M=o.matrix_world; I=M.inverted(); V=np.array([(M@v.co)[:] for v in me.vertices]); NS=8583
R=V[NS:9933].reshape(150,9,3); PK=V[9933:10317].reshape(48,8,3); FS=[tuple(p.vertices) for p in me.polygons if max(p.vertices)<NS]; T=BVHTree.FromPolygons([tuple(v) for v in V[:NS]],FS)
ray=lambda x,z:(lambda h: None if h is None or h.y>-.03 else h.y)(T.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))[0])
# a smooth front surface y=f(x,z), also across the open neck (thin plate spline)
rng=np.random.default_rng(1); sh=V[:NS]; m=(abs(sh[:,0])<.12)&(sh[:,1]<-.06)&(sh[:,2]>.99)&(sh[:,2]<1.27); c=[p for p in sh[m] if (lambda y:y is not None and abs(y-p[1])<.002)(ray(p[0],p[2]))]; c=np.array(c); c=c[rng.permutation(len(c))[:420]]; r0=R[[k for k in range(20,81)],4]+np.array([0,.0036,0]); c=np.vstack([c,r0])
X=np.c_[c[:,0],c[:,2]]*10
def K(a,b): d=((a[:,None]-b[None])**2).sum(2); return .5*d*np.log(d+1e-12)
n=len(c); Pn=np.c_[np.ones(n),X]; W_=np.linalg.solve(np.block([[K(X,X)+np.eye(n)*g('reg',.004),Pn],[Pn.T,np.zeros((3,3))]]),np.r_[c[:,1],0,0,0])
def f(x,z): q=np.c_[np.atleast_1d(x),np.atleast_1d(z)]*10; return K(q,X)@W_[:n]+np.c_[np.ones(len(q)),q]@W_[n:]
print('Q fit mm',(abs(f(c[:,0],c[:,2])-c[:,1])*1000).max().round(1),'centre',[(z,(f(0,z)[0]*100).round(1)) for z in(1.24,1.2,1.16,1.12,1.08,1.04)])
# centre line of the band
W=g('w',.029); zv=g('zv',1.088); h=W/2
def side(p0,sg):   # from the neck ring to the point of the V, then into the vertical button band. sg -1 = her right (on top)
    a=np.array([p0[0],p0[2]]); d=np.array([0,zv])-np.array([a[0]-sg*h*.97,a[1]]); L=np.linalg.norm(d); nrm=np.array([sg*abs(d[1]),abs(d[0])])/L
    v=np.array([0,zv])+nrm*h; return [a+(v-a)*t for t in np.linspace(0,1,40)]
ka,kb=int(g('ka',80)),int(g('kb',22)); la=side(R[ka,4],-1); lb=side(R[kb,4],1); zb=PK[-1,4,2]
def poly(L,end): L=[np.array(p) for p in L]+[np.array([0,z]) for z in np.arange(zv-.052,end,-.004)]; return np.array(L)
def resamp(C,st): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; t=np.linspace(0,s[-1],int(round(s[-1]/st))+1); return np.stack([np.interp(t,s,C[:,a]) for a in range(C.shape[1])],1)
def smooth(C,n,lo=0):
    C=C.copy()
    for _ in range(n): C[1:-1]=.5*C[1:-1]+.25*C[2:]+.25*C[:-2]
    return C
pa=smooth(resamp(poly(la,zb),.004),int(g('curve',70))); pb=smooth(resamp(poly(lb,zv-.062),.004),int(g('curve',70)))
def base(p): 
    y=np.array([f(q[0],q[1])[0] if q[1]>1.0 else np.nan for q in p])
    for i,q in enumerate(p):
        r_=ray(q[0],q[1]); 
        if q[1]<1.03 and r_ is not None: w=np.clip((1.03-q[1])/.03,0,1); y[i]=r_*w+(0 if np.isnan(y[i]) else y[i])*(1-w) if w<1 else r_
        if np.isnan(y[i]): y[i]=y[i-1]
    return np.c_[p[:,0],y,p[:,1]]
ca,cb=base(pa),base(pb); print('Q band A',ca[[0,10,20,30,40,50,-1]].round(3).tolist(),'B',cb[[0,10,20,30,-1]].round(3).tolist())
ks=[k%150 for k in range(ka+1,150+kb)]; rc=[]; ra=[]
for k in ks:
    a=R[k,7]-R[k,1]; a/=np.linalg.norm(a); nn=R[k,4]-(R[k,0]+R[k,8])/2; nn-=a*(nn@a); nn/=np.linalg.norm(nn); rc.append((R[k,1]+R[k,7])/2-nn*.0030); ra.append(a)
C=np.vstack([ca[::-1],np.array(rc),cb]); nA,nR,nB=len(ca),len(rc),len(cb); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
j0,j1=nA,nA+nR   # soften the two joins
Cs=smooth(C,14); w=np.array([max(0,1-min(abs(i-j0),abs(i-j1))/9) for i in range(len(C))])[:,None]; C=C*(1-w)+Cs*w
Tn=np.gradient(C,axis=0); Tn/=np.linalg.norm(Tn,axis=1)[:,None]; AC=np.zeros_like(C)
for i in range(len(C)):
    if j0<=i<j1: AC[i]=ra[i-j0]
    else:
        x,z=C[i,0],C[i,2]; e=.006; z_=max(z,1.0); gx=(f(x+e,z_)-f(x-e,z_))[0]/(2*e); gz=(f(x,z_+e)-f(x,z_-e))[0]/(2*e) if z>1.03 else Tn[i,1]/(Tn[i,2] or 1); nn=np.array([gx,-1,gz]); a=np.cross(nn,Tn[i]); a/=np.linalg.norm(a); AC[i]=a*(np.sign(a[0]) or 1)*(-1 if i<j0 else 1)   # outward = away from the opening
for _ in range(12): AC[1:-1]=.5*AC[1:-1]+.25*AC[2:]+.25*AC[:-2]
AC-=Tn*(AC*Tn).sum(1)[:,None]; AC/=np.linalg.norm(AC,axis=1)[:,None]; N=np.cross(Tn,AC); mid=V[:NS].mean(0); sg=np.sign(sum(N[i]@(C[i]-np.array([0,-.02,C[i,2]])) for i in range(0,len(C),5))); N*=sg
Wk=np.array([np.linalg.norm(R[k,7]-R[k,1])*1.04 for k in ks]); WD=np.r_[np.full(nA,W),Wk,np.full(nB,W)]
for _ in range(30): WD[1:-1]=.5*WD[1:-1]+.25*WD[2:]+.25*WD[:-2]
# free edge (the neck line, then the front edge) = thick and round; joined edge = goes down into the knit
prof=[(.80,-.0022),(.12,-.0026),(.015,-.0014),(-.02,.0010),(.005,.0031),(.07,.0043),(.20,.0046),(.40,.0044),(.62,.0042),(.84,.0038),(.94,.0029),(.985,.0012),(1.0,-.0018)]; m_=len(prof)
top=max(q for _,q in prof); sm=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1)); LF=np.zeros(len(C))
for i in range(nA):   # the upper band goes over the lower one
    z=C[i,2]; LF[i]=g('stack',.0040)*sm((zv+.045-z)/.035)*(1-.75*sm((zv-.050-z)/.040))
def sect(i,l=0,sc=1): return np.array([C[i]+AC[i]*(w-.5)*WD[i]+N[i]*(t*sc+LF[i]+l) for w,t in prof])
def under(i,l):   # how far the section must go up so that the knit stays 1.2 mm below it
    q=sect(i,l); need=0
    for j in range(5,m_-2):
        hit=T.ray_cast(Vector(q[j]+N[i]*.03),Vector(-N[i]),.05); 
        if hit[0] is not None and hit[1].dot(Vector(N[i]))>0: need=max(need,.0012-(.03-hit[3])*1.0 if False else .0014-((q[j]-np.array(hit[0]))@N[i]))
    return need
nd=np.array([under(i,0) for i in range(len(C))]); lf=np.array([nd[max(0,i-3):i+4].max() for i in range(len(C))])
for _ in range(20): lf[1:-1]=.5*lf[1:-1]+.25*lf[2:]+.25*lf[:-2]
print('Q lift for the knit max mm',(lf.max()*1000).round(1),'at z',C[lf.argmax()].round(3)); LF+=np.maximum(lf,0)
Qs=np.array([sect(i,0,1 if i<nA+nR else 1-.5*sm((zv-.02-C[i,2])/.04)) for i in range(len(C))]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; aw=np.r_[0,np.cumsum([math.hypot((prof[j+1][0]-prof[j][0])*W,prof[j+1][1]-prof[j][1]) for j in range(m_-1)])]; aw=aw-aw[4]+.004
VV=[tuple(p) for q in Qs for p in q]; FF=[];UU=[];MM=[]
def face(q,u,want,mt):
    p=[np.array(VV[x]) for x in q]; 
    if np.cross(p[2]-p[0],p[3]-p[1])@want<0: q=q[::-1]; u=u[::-1]
    FF.append(tuple(q)); UU.append(u); MM.append(mt)
fl=None
for i in range(len(C)-1):
    for j in range(m_-1):
        q=[i*m_+j,(i+1)*m_+j,(i+1)*m_+j+1,i*m_+j+1]; u=[(aw[j],s[i]),(aw[j],s[i+1]),(aw[j+1],s[i+1]),(aw[j+1],s[i])]
        if fl is None: a=[np.array(VV[x]) for x in [5*0+7,m_+7,m_+8,8]]; fl=np.cross(a[2]-a[0],a[3]-a[1])@N[0]<0
        FF.append(tuple(q[::-1] if fl else q)); UU.append(u[::-1] if fl else u); MM.append(1)
for i,d in((0,1),(len(C)-1,-1)):   # closed ends
    b=len(VV); mc=Qs[i][1:-1].mean(0); VV.append(tuple(mc)); out=-Tn[i]*d
    for j in range(m_-1):
        q=[i*m_+j,i*m_+j+1,b]; p=[np.array(VV[x]) for x in q]; u=[(aw[j],s[i]),(aw[j+1],s[i]),((aw[j]+aw[j+1])/2,s[i]+.003)]
        if np.cross(p[1]-p[0],p[2]-p[0])@out<0: q=q[::-1]; u=u[::-1]
        FF.append(tuple(q)); UU.append(u); MM.append(1)
# weights: one set for each section, from the knit, even along the band
GN=[x.name for x in o.vertex_groups]; GW=np.zeros((len(V),len(GN)))
for v in me.vertices:
    for x in v.groups: GW[v.index,x.group]=x.weight
kd=KDTree(NS); [kd.insert(tuple(p),i) for i,p in enumerate(V[:NS])]; kd.balance(); SW=np.zeros((len(C),len(GN)))
for i in range(len(C)):
    if j0<=i<j1: SW[i]=GW[NS+ks[i-j0]*9:NS+ks[i-j0]*9+9].mean(0); continue
    for co,k,ds in kd.find_n(Vector(C[i]),12): SW[i]+=GW[k]/(ds+.004)**2
SW/=SW.sum(1)[:,None]
for _ in range(25): SW[1:-1]=.5*SW[1:-1]+.25*SW[2:]+.25*SW[:-2]
def four(x): k=np.argsort(-x)[:4]; y=x[k]/x[k].sum(); return [(GN[a],b) for a,b in zip(k,y) if b>1e-4]
WW=[four(SW[i]) for i in range(len(C)) for _ in range(m_)]+[four(SW[0]),four(SW[-1])]
# buttons: five, the first one directly below the point of the V
bt=[(10317+192*k,10317+192*k+192) for k in range(6)]; ue=me.uv_layers['UVMap'].data; z1,z5=zv-g('b1',.020),.8185; aidx=np.arange(nA)
for b,z in zip([bt[0],bt[1],bt[2],bt[3],bt[5]],np.linspace(z1,z5,5)):
    i=aidx[np.argmin(abs(C[:nA,2]-z))]; P=V[b[0]:b[1]]; o0=P[:160].reshape(8,20,3); n0=np.cross(o0[2,0]-o0[2].mean(0),o0[2,5]-o0[2].mean(0)); n0/=np.linalg.norm(n0); n0*=np.sign(n0@np.array([0,-1,0])); n1=N[i]; ax=np.cross(n0,n1); cs=n0@n1; Kx=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); Rm=np.eye(3)+Kx+Kx@Kx/(1+cs)
    q=(P-P[:160].mean(0))@Rm.T; q=q-n1*(q@n1).min()+C[i]+n1*(LF[i]+.0044); base_=len(VV); VV+=[tuple(x) for x in q]; WW+=[four(SW[i])]*len(q)
    for p in me.polygons:
        if b[0]<=min(p.vertices) and max(p.vertices)<b[1]: FF.append(tuple(v-b[0]+base_ for v in p.vertices)); UU.append([tuple(ue[l].uv) for l in p.loop_indices]); MM.append(p.material_index)
# the knit: remove the old band, button band and buttons, and what is inside the V
xa=lambda z:np.interp(z,C[:nA,2],C[:nA,0]); so=np.argsort(cb[:,2]); xb=lambda z:np.interp(z,cb[so,2],cb[so,0]); zc=zv-.012
ins_=lambda p: p[2]>zc and p[2]<1.26 and p[1]<-.05 and xa(p[2])+.001<p[0]<xb(p[2])-.001
import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); kill=[x for x in bm.faces if any(NS<=v.index<11469 for v in x.verts) or ins_(M@x.calc_center_median())]; print('Q knit faces cut',sum(1 for x in kill if min(v.index for v in x.verts)<NS)); bmesh.ops.delete(bm,geom=kill,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(me); bm.free()
nm=bpy.data.meshes.new('band'); nm.from_pydata([tuple(I@Vector(v)) for v in VV],[],FF); no=O.new('band',nm); S.collection.objects.link(no); no.matrix_world=M
for x in me.materials: nm.materials.append(x)
ul=nm.uv_layers.new(name='UVMap').data
for p,u,mt in zip(nm.polygons,UU,MM):
    p.material_index=mt; p.use_smooth=True
    for l,x in zip(p.loop_indices,u): ul[l].uv=x
for i,wt in enumerate(WW):
    for k,x in wt: (no.vertex_groups.get(k) or no.vertex_groups.new(name=k)).add([i],x,'REPLACE')
bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.hide_viewport=False; no.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
# the top below: in the open V it lies near the knit, as cloth does between the breasts
b=O['Maria_Blouse']; Mb=b.matrix_world; Ib=Mb.inverted(); k_=0
for v in b.data.vertices:
    p=np.array((Mb@v.co)[:]); w=sm((.075-abs(p[0]))/.035)*sm((1.225-p[2])/.07)
    if w<=0 or p[1]>-.04 or p[2]<1.0: continue
    d=f(p[0],p[2])[0]+g('gap',.0100)-p[1]
    if d<0: v.co=Ib@Vector(p+np.array([0,d*w,0])); k_+=1
print('Q top moved',k_,'cardigan verts',len(o.data.vertices),[x.name for x in o.modifiers]); bpy.ops.wm.save_as_mainfile(filepath=A_[1],copy=True)
