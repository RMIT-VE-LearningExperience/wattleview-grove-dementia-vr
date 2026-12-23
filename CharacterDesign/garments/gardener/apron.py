"""apron.py: canvas bib apron over the simulated shirt and trousers of Enzo. python apron.py [nosim]  -> work/Enzo_Apron.npz"""
import sys; from tailor import *
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter1d,gaussian_filter
who='enzo'; Who='Enzo'; b=Body(who); b.level(); P=b.posed(1.)
def garm(n): d=np.load(HERE+f'/work/{n}.npz'); V=b.skin(d['R'],d['W'],1.); return d,V
sd_,SV=garm('Enzo_Shirt'); td_,TV=garm('Enzo_Trousers'); g=lambda k:b.group(k)
armW=lambda W:W[:,g(('arm','hand','index','middle','ring','pinky','thumb'))].sum(1)
keep=(armW(sd_['W'])<.5)&np.isin(sd_['part'],['cloth','pocket','flap','placket','button'])&(abs(SV[:,0])<.215); pts=np.vstack([SV[keep&(SV[:,2]>.95)],TV])
# ---- smooth hull of the dressed body: radius R(z, angle); angle 0 = front (-y), + = left side (+x)
GZ=np.arange(.46,1.44,.01); NA=180; th=np.arange(NA)/NA*2*np.pi; CY=float(np.median(pts[abs(pts[:,2]-.96)<.02][:,1]))
def rad(q,off):
    p=q[:,:2]-np.array([0,CY]); h=p[ConvexHull(p).vertices]; h=np.vstack([h,h[:1]]); e=np.concatenate([np.linspace(a,c,60)[:-1] for a,c in zip(h[:-1],h[1:])]); a=np.arctan2(e[:,0],-e[:,1])%(2*np.pi); r=np.hypot(*e.T); o=np.argsort(a); return np.interp(th,a[o],r[o],period=2*np.pi)+off
R=np.array([rad(pts[abs(pts[:,2]-z)<.012],.0045) for z in GZ]); Rm=np.maximum.reduce([np.roll(R,k,0) if k else R for k in(0,)]); R=gaussian_filter(Rm,(1.6,1.5),mode=('nearest','wrap')); R=np.maximum(R,Rm-.0015)
def onhull(z,a,off=0.): 
    zi=np.clip((np.asarray(z)-GZ[0])/.01,0,len(GZ)-1.001); ai=(np.asarray(a)%(2*np.pi))/(2*np.pi)*NA; i=zi.astype(int); j=ai.astype(int)%NA; fz,fa=zi-i,ai-np.floor(ai); k=(j+1)%NA; r=(R[i,j]*(1-fa)+R[i,k]*fa)*(1-fz)+(R[i+1,j]*(1-fa)+R[i+1,k]*fa)*fz+off; return np.stack([r*np.sin(a),CY-r*np.cos(a),np.broadcast_to(z,np.shape(r))],-1)
def arc(z,s): # arc length s from the front centre at height z -> angle
    a=np.linspace(0,np.pi,400); q=onhull(np.full(400,z),a); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; return np.sign(s)*np.interp(abs(s),L,a)
ZW=.962; ZT=1.300; zz=np.linspace(ZW,ZT,80); fr=onhull(zz,0*zz); LB=np.linalg.norm(np.diff(fr,axis=0),axis=1).sum()+.002; print('Q bib length',round(LB,4),'waist girth',round(float(np.linalg.norm(np.diff(onhull(np.full(181,ZW),np.linspace(0,2*np.pi,181)),axis=0),axis=1).sum()),3))
# ---- pattern: y 0 = waist line
BW,WW,HW=.122,.250,.290; HB=.372; yb=LB
right=np.vstack([poly((HW,-HB),(WW+.018,-.12)),bez((WW+.018,-.12),(WW+.006,-.05),(WW,-.03),(WW,.0),14)[1:],bez((WW,0),(WW-.004,.060),(BW+.024,yb*.42),(BW+.004,yb*.92),30)[1:],poly((BW,yb))]); left=right[::-1]*np.array([-1,1]); xh=np.linspace(-HW,HW,40); hem=np.stack([xh,-HB+.006*(xh/HW)**2],1); right[0]=hem[-1]; left[-1]=hem[0]
pan=Panel('A',[('hem',hem),('R',right),('top',np.stack([np.linspace(BW,-BW,20),np.full(20,yb)-.004*np.cos(np.linspace(-1,1,20)*np.pi/2)+0],1)),('L',left)]); e=dict(pan.e); e['top'][0]=right[-1]; e['top'][-1]=left[0]; out=np.vstack([e['hem'],right[1:],e['top'][1:],left[1:]])
C=Cloth([pan],[],.0095)
def zof(y): return ZW+np.where(y>=0,y*(ZT-ZW)/LB,y*.985)
f=HERE+'/work/enzo_apron_sim.npz'
def place(n,u,off=.006): z=float(zof(u[1])); return onhull(z,arc(max(z,.60),u[0]),off)
C.init(place)
if 'nosim' in sys.argv: C.physics(); C.x=np.load(f)['x']
else:
    C.physics(rho=.36,kw=420,kf=420,ks=60,B=2.2e-4,press=0,seamB=1.)
    ii=lambda a:np.arange(len(a)-1)
    n=len(GZ); I,J=np.meshgrid(np.arange(n-1),np.arange(NA),indexing='ij'); id=lambda x,y:x*NA+y%NA; HF=np.vstack([np.stack([id(I,J),id(I,J+1),id(I+1,J+1)],-1).reshape(-1,3),np.stack([id(I,J),id(I+1,J+1),id(I+1,J)],-1).reshape(-1,3)]); HV=np.stack([onhull(np.full(NA,z),th) for z in GZ]).reshape(-1,3); N=vnormals(HV,HF)
    if ((HV-HV.mean(0))*N)[:,:2].sum()<0: HF=HF[:,::-1]; N=-N
    hw=b.W[:,g(('hand','index','middle','ring','pinky','thumb'))].sum(1)+b.W[:,g(('lowerarm',))].sum(1); m=(hw>.5)&(np.arange(len(P))<b.nb); BF=b.F[m[b.F].all(1)]; us=np.unique(BF); mp=-np.ones(len(P),int); mp[us]=np.arange(len(us)); HN=vnormals(P,b.F)[us]; hand=P[us]+HN*.005
    V=np.vstack([HV,hand]); F=np.vstack([HF,mp[BF]+len(HV)]); N=np.vstack([N,HN]); cols=lambda k:(V,V,N,F)
    for i in range(C.n):
        u=C.uv[np.where(C.g==i)[0][0]] if i==0 else None
    uv=np.zeros((C.n,2)); uv[C.g]=C.uv
    for i,u in enumerate(uv):
        if abs(u[1])<.011: C.pins[i]=(place('A',u,.0035),200.)
        elif u[1]>yb-.012 and abs(u[0])>BW-.022: C.pins[i]=(place('A',u,.004),120.)
        elif u[1]>yb-.012: C.pins[i]=(place('A',u,.004),4.)
    C.thick[:]=.0035
    C.run(60,cols,damp=8,rself=.005,nsub=20,mu=.25); C.run(110,cols,damp=lambda q:3 if q<70 else 9,rself=.005,nsub=22,mu=.3); np.savez(f,x=C.x)
X=C.surf(smooth=2); st=np.linalg.norm(X[C.E[:,0]]-X[C.E[:,1]],axis=1); print('Q nan',np.isnan(X).sum(),'z',X[:,2].min().round(3),X[:,2].max().round(3),'x',X[:,0].min().round(3),X[:,0].max().round(3))
if C.N[np.argmin(X[:,1])][1]>0: print('Q normals to the inside: flip'); C.N=-C.N
# ---- push the finished sheet out of shirt and trousers
Vs=np.vstack([SV,TV]); 
def tr(d): q=d['F']; a=q[:,:3]; k=q[:,3]>=0; return np.vstack([a,q[k][:,[0,2,3]]])
for d,V in((sd_,SV),(td_,TV)):
    kd=cKDTree(V); dd,j=kd.query(X,6); lift=((V[j]-X[:,None])*C.N[:,None]).sum(2); lat=np.sqrt(np.maximum(dd**2-lift**2,0)); need=np.where(lat<.007,lift+.0022,-1).max(1); need=np.clip(need,0,.02); print('Q points pushed',(need>0).sum(),'max mm',(need.max()*1000).round(1)); A=lap(C.n,C.E)
    for _ in range(4): need=np.maximum(need,A@need*.92)
    X+=C.N*need[:,None]
uv_=np.zeros((C.n,2)); uv_[C.g]=C.uv; u_,v_=uv_.T; lo=smooth01(-v_,.02,.34); hi_=smooth01(v_,.015,.08)*(1-smooth01(v_,.22,.33)); cr=lambda x,w:np.exp(-(x/w)**2)
fold=lo*(.0060*(1+np.sin(u_*52+2.1+3*v_))/2+.0032*(1+np.sin(u_*91-1+5*v_))/2)+hi_*(.0042*cr(v_-.055-.30*(u_+.08),.012)+.0036*cr(v_-.085+.42*(u_-.07),.014)+.0030*cr(v_-.150-.22*u_,.016))+smooth01(-v_,.0,.03)*(1-smooth01(-v_,.03,.12))*.0030*(1+np.sin(u_*70))/2
X=X+C.N*fold[:,None]   # soft folds of heavy cloth: a cloth this stiff and this flat gives almost none by itself
C.x=X; X=C.surf(smooth=0); 
if C.N[np.argmin(X[:,1])][1]>0: C.N=-C.N
# ---------------- finish
src=open(HERE+'/trousers_finish.py').read(); MT='M_apron'; exec(src[src.index('def strip('):src.index("for S_,sg in(('L',1)")]); exec(src[src.index('def finish('):src.index('\nlegs=')]); _st=stitch; stitch=lambda c,off=.0010,w=.0011,mat='M_apron_stitch',step=.012:_st('A',np.asarray(c,float),off,w,mat,step)
me=Mesh(); me.add(X,C.F,C.uv[C.F0],MT,'cloth'); sh=open(HERE+'/shirt_finish.py').read(); exec(sh[sh.index('def slab('):sh.index('def clear(')])
def inward(c,closed=True): d=dirn(c); q=c+d*.004; s=1 if inside(out,q[len(q)//2:len(q)//2+1])[0] else -1; return d*s
def rim(c,w=.011): # folded hem along an outline curve
    c=resample(np.asarray(c),max(2,round(plen(c)/.009))); d=inward(c); rows=[(w,.0002),(w-.0006,.0011),(.0012,.0012),(-.0004,.0004),(-.0004,-.0010),(.0012,-.0016),(w,-.0014)]; bandp('A',np.stack([c+d*a for a,_ in rows],1),np.array([o for _,o in rows]),MT,'hem'); cc=(c+d*(w-.0022)); stitch(cc[1:-1],off=.0015)
for k in('hem','R','top','L'): rim(e[k])
rng=np.random.default_rng(5)
def pocket(x0,x1,y0,y1,depth,sag=.004,div=None,tilt=0.,seed=1,bump=None):
    """patch pocket in pattern space: folded top with stitches, open mouth with depth"""
    a,b_=38,30; u=np.linspace(-1,1,a); v=np.linspace(0,1,b_); U,Vv=np.meshgrid(u,v,indexing='ij'); r=np.random.default_rng(seed); nz=gaussian_filter(r.normal(size=(a,b_)),(4,5)); nz/=abs(nz).max()
    side=1-np.abs(U)**5; low=smooth01(Vv,0,.16); lift=.0018+(depth*(.62+.38*Vv)+.0022*nz)*side*low
    if bump is not None: lift=lift+bump[1]*np.exp(-((U-bump[0])/.11)**2)*smooth01(Vv,.12,.4)
    if div is not None: lift=.0018+(lift-.0018)*(1-.80*np.exp(-((U-div)/.10)**2))
    x=(x0+x1)/2+U*(x1-x0)/2*(1-.0*Vv); y=y0+Vv*(y1-y0)-sag*(1-U**2)*Vv**4+tilt*U*Vv
    q=np.stack([x,y],-1); p,_=C.at('A',q.reshape(-1,2),lift.ravel()); p=p.reshape(a,b_,3); n0=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1))); _,Na=C.at('A',q.reshape(-1,2),0.); s=np.sign((n0*Na.reshape(a,b_,3)).sum()); n0*=s
    G=np.concatenate([p,p[:,-1:]+np.array([0,0,.0008]),p[:,-1:]-n0[:,-1:]*.0024,p[:,-2:-9:-1]-n0[:,-2:-9:-1]*.0024],1); q2=np.concatenate([q,q[:,-1:]+[0,.0015],q[:,-1:]+[0,.003],q[:,-1:]+np.stack([0*np.arange(1,8),.003+np.arange(1,8)*(y1-y0)/29],-1)[None]],1); me.grid(G,q2,MT,'pocket')
    for sg in(0,a-1): # closed sides: the skirt of the pocket goes down to the apron
        c=q[sg]; o=np.stack([lift[sg],0*lift[sg]-.0003],1); w=.0012*(1 if sg else -1); pp,_=C.at('A',np.stack([c,c+[w,0]],1).reshape(-1,2),o.ravel()); me.grid(pp.reshape(b_,2,3),np.stack([c,c+[w,0]],1),MT,'pocketside')
    o=np.stack([lift[:,0],0*lift[:,0]-.0003],1); c=q[:,0]; pp,_=C.at('A',np.stack([c,c-[0,.0012]],1).reshape(-1,2),o.ravel()); me.grid(pp.reshape(a,2,3),np.stack([c,c-[0,.0012]],1),MT,'pocketside')
    def line(i0,j0,w=.0011,off=.0006): # stitch line over the pocket sheet (index space)
        i0,j0=np.asarray(i0,float),np.asarray(j0,float); from scipy.ndimage import map_coordinates as mc; S=lambda A,i,j:np.stack([mc(A[...,k],[i,j],order=1) for k in range(A.shape[-1])],-1); P0=S(p,i0,j0)+S(n0,i0,j0)*off; T=unit(np.gradient(P0,axis=0)); D=unit(np.cross(S(n0,i0,j0),T))*w/2; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P0,axis=0),axis=1))]; me.grid(np.stack([P0-D,P0+D],1),np.stack([np.stack([s_,0*s_],1),np.stack([s_,0*s_+w],1)],1),'M_apron_stitch','stitch')
    wi=(x1-x0)/(a-1); hi=(y1-y0)/(b_-1); k=np.linspace(0,1,40)
    for ins in(.0035,.0095): i=ins/wi; j=ins/hi; line(np.full(40,i),k*(b_-1-j)+j); line(np.full(40,a-1-i),k*(b_-1-j)+j); line(i+k*(a-1-2*i),np.full(40,j))
    line(k*(a-1),np.full(40,b_-1-.018/hi))
    if div is not None: line(np.full(40,(div+1)/2*(a-1)),k*(b_-1))
    return lambda uu,vv,o=0.:C.at('A',np.array([[(x0+x1)/2+uu*(x1-x0)/2,y0+vv*(y1-y0)]]),o)
pc=pocket(-.082,.082,-.232,-.078,.013,seed=2); pl=pocket(.094,.206,-.226,-.066,.027,tilt=-.004,seed=3); pr=pocket(-.206,-.094,-.226,-.066,.027,tilt=.004,seed=4); pb=pocket(-.076,.076,yb-.178,yb-.048,.0055,sag=.002,div=.42,seed=6,bump=(.72,.0085))
# things in the pockets: wooden handles, a folded cloth, a pen
up=np.array([0,0,1.])
def stick(f,u,z0,z1,lean,r,mat,o=.008,prof=None,k=12):
    p0,n=f(u,.45,o); p0=p0[0]; n=n[0]; p1,_=f(u,1.0,o+.0015); d=unit(unit(p1[0]-p0)+np.array(lean)); t=np.linspace(0,1,14); L=z0+z1; path=p0+d*(t*L)[:,None]; rr=np.full(14,r) if prof is None else r*np.interp(t,*prof); tube(me,path,rr,mat,'tool',k=k); return path[-1],d,n
stick(pl,-.30,.075,.075,(.02,.0,0),.0078,'M_wood',.0100,([0,.55,.8,.9,.96,1],[1,.95,1.1,1.12,.85,.35])); stick(pl,.12,.075,.092,(.10,-.02,0),.0075,'M_wood',.0100,([0,.5,.75,.92,.97,1],[1,.85,1.1,1.05,.8,.3])); stick(pl,.52,.075,.066,(.16,0,0),.0045,'M_metal',.0100)
# folded grey cloth in the right pocket
p0,n=pr(0.,.50,.0105); p0,n=p0[0],n[0]; p1,_=pr(0.,1.,.0115); up_=unit(p1[0]-p0); sx=unit(np.cross(up,n)); 
for i,(w,h,dx,do) in enumerate(((.036,.098,-.004,.0045),(.034,.088,.004,-.0015))):
    a=np.linspace(-1,1,24); vv=np.linspace(0,1,16); A_,B_=np.meshgrid(a,vv,indexing='ij'); q=p0+sx*(A_*w+dx)[...,None]+up_*(B_*h)[...,None]+n*(do+.0022*np.sin(A_*3.1+i*2+B_*1.5)+.0012*np.cos(A_*7+B_*3))[...,None]; q[...,2]-=.004*A_**2*B_; slab(q,np.stack([A_*w,B_*h],-1),.0042,'M_rag','rag')
e1,d,n=stick(pb,.72,.070,.032,(.02,0,0),.0040,'M_pen',.0050,k=14); d2=unit(d); q=e1-d2*.002; tube(me,np.array([q,q+d2*.004,q+d2*.0065]),[.0040,.0036,.0015],'M_metal','pen',k=12); c0=e1+n*.0052; tube(me,np.stack([e1+d2*.001,c0+d2*.0005,c0-d2*.004,c0-d2*.030,c0-d2*.034-n*.001]),.0011,'M_metal','pen',k=6)
# ---- waist strap, 3.5 cm, all round, over the apron and over the edge of the trousers
q=np.vstack([X,SV[keep],TV]); Rz=[]; zs=np.linspace(ZW-.0175,ZW+.0175,6)
for z in zs: Rz.append(rad(q[abs(q[:,2]-z)<.008],.0030))
Rz=np.array(Rz); Rz=gaussian_filter(Rz,(1.0,1.2),mode=('nearest','wrap')); Rz=np.maximum(Rz,Rz.mean(0)-.002); n_=NA; pr_=np.stack([np.stack([r*np.sin(th),CY-r*np.cos(th),np.full(NA,z)+.0012*np.sin(3*th+1)],-1) for r,z in zip(Rz,zs)],1); sL=np.r_[0,np.cumsum(np.linalg.norm(np.roll(pr_[:,2],-1,0)-pr_[:,2],axis=1))]
U_=np.stack(np.broadcast_arrays(sL[:,None],zs[None]),-1); 
def ringslab(Pm,U,th_,mat,part):
    c=Pm.mean((0,1)); o=unit((Pm-c)*np.array([1,1,0])); h=th_/2; upv=np.array([0,0,h*.8]); A=[Pm[:,j]+o[:,j]*h for j in range(Pm.shape[1])]; B=[Pm[:,j]-o[:,j]*h for j in range(Pm.shape[1])]; G=np.stack([Pm[:,0]-upv]+A+[Pm[:,-1]+upv]+B[::-1]+[Pm[:,0]-upv],1); a=U[...,0:1]; k=G.shape[1]; v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0))]; me.grid(G,np.stack(np.broadcast_arrays(U[:,:1,0],v[None]),-1),mat,part,closed=True); return o
o=ringslab(pr_,U_,.0032,'M_apron_strap','strap')
for j,s in((0,.0035),(-1,-.0035)): c=pr_[:,j]+o[:,j]*.0022+np.array([0,0,s]); me.grid(np.stack([c-[0,0,.00055],c+[0,0,.00055]],1),np.stack([np.stack([sL,0*sL],1),np.stack([sL,0*sL+.0011],1)],1),'M_apron_stitch','stitch',closed=True)
# ---- neck straps: bib corner -> below the collar
cl=np.isin(sd_['part'],['cloth','pocket','flap','seam','stitch'])&(armW(sd_['W'])<.6); Vb=np.vstack([SV[cl],X]); Sm=sd_['F'][:, :3]
ti=tr(sd_); ti=ti[cl[ti].all(1)]; SN=vnormals(SV,ti); Nb=unit(SV-np.array([0,.02,1.2])); SN=SN*np.sign((SN*Nb).sum())
tipc=SV[sd_['part']=='collar']
CV=SV.copy(); colm=np.isin(sd_['part'],['collar','stitch','seam'])
for sg in(1,-1):
    P0,n=C.at('A',np.array([[sg*(BW-.018),yb-.030]]),.0022); top0,_=C.at('A',np.array([[sg*(BW-.018),yb+.001]]),.0024); P0,top0=P0[0],top0[0]
    cand=SV[cl&(abs(SV[:,0]-sg*.076)<.006)&(armW(sd_['W'])<.5)]; G_=cand[np.argmax(cand[:,2])]; t=np.linspace(0,1,46)[:,None]; path=np.vstack([P0+(top0-P0)*np.linspace(0,1,5)[:,None][:-1],top0+(G_-top0)*t]); path[4:,1]-=.05*np.sin(np.pi*t[:,0])
    for it in range(60):
        k=cKDTree(SV[cl]); d_,j=k.query(path,6); w=1/(d_+.004)**2; w/=w.sum(1,keepdims=True); ps=(SV[cl][j]*w[...,None]).sum(1); ns=unit((SN[cl][j]*w[...,None]).sum(1)); h=((path-ps)*ns).sum(1); path[5:]-=(ns*(h-.0040)[:,None])[5:]*.7; s=path.copy(); s[5:-1]=.5*path[5:-1]+.25*(path[6:]+path[4:-2]); path=s
    near_=cKDTree(tipc).query(path)[0]; near_[:12]=1; i_=int(np.argmax(near_<.0075)) if (near_<.0075).any() else len(path)-6; ie_=i_; i_=min(i_+int(round(.024/np.linalg.norm(path[20]-path[19]))),len(path)-1); dn_=smooth01(np.arange(len(path)),ie_-9,ie_-2); path-=ns*(dn_*.0034)[:,None]; path=path[:i_+1]; ns=ns[:i_+1]; print('Q strap ends at point',i_,'of 50')
    path[4]=top0; T=unit(np.gradient(path,axis=0)); ns[:5]=n[0]; 
    for _ in range(6): ns[1:-1]=unit(.5*ns[1:-1]+.25*ns[2:]+.25*ns[:-2])
    # the collar leaf lies over the strap: lift it there
    q=np.where(colm&(np.linalg.norm(SV-path[-1],axis=1)<.075))[0]; dd_,j=cKDTree(path[max(ie_-6,0):]).query(SV[q]); j=j+max(ie_-6,0); r_=SV[q]-path[j]; h_=(r_*ns[j]).sum(1); sd2=unit(np.cross(T[j],ns[j])); la=abs((r_*sd2).sum(1)); al=abs((r_*T[j]).sum(1)); isc=sd_['part'][q]=='collar'; cen=isc&(la<.013)&(al<.006); need=float(np.clip(.0036-np.percentile(h_[cen&(h_>-.004)],4),0,.007)) if cen.any() else 0.; fall=(1-smooth01(la,.013,.034))*(1-smooth01(al,.004,.024)); g_=isc|(h_>.0005); CV[q[g_]]+=(ns[j]*(need*fall)[:,None])[g_]; print('Q collar lifted mm',round(need*1000,1),'points',int((fall[g_]>.1).sum()))
    S=unit(np.cross(T,ns)); w=np.linspace(-.0115,.0115,5); Pm=path[:,None]+S[:,None]*w[None,:,None]; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; slab(Pm,np.stack(np.broadcast_arrays(s_[:,None],w[None]),-1),.0024,'M_apron_strap','strap')
    for e_ in(-.0085,.0085): c=path+S*e_+ns*.0017; me.grid(np.stack([c-S*.0005,c+S*.0005],1),np.stack([np.stack([s_,0*s_],1),np.stack([s_,0*s_+.001],1)],1),'M_apron_stitch','stitch')
    i=int(np.searchsorted(s_,.062)); c,T1,n1,S1=path[i],T[i],ns[i],S[i]; fr_=[(-1,-1),(1,-1),(1,1),(-1,1)]; rc=[]
    for a in np.linspace(0,2*np.pi,29): ca_,sa_=np.cos(a),np.sin(a); f_=lambda x:np.sign(x)*abs(x)**.35; rc.append(c+S1*f_(ca_)*.0155+T1*f_(sa_)*.0095+n1*.0022)
    tube(me,np.array(rc),.0014,'M_metal','buckle',k=7,close=False); tube(me,np.array([c-S1*.0155+n1*.0030,c+S1*.0155+n1*.0030]),.0013,'M_metal','buckle',k=7)
    # rivet on the bib corner
    c,n1=C.at('A',np.array([[sg*(BW-.018),yb-.017]]),.0036); c,n1=c[0],n1[0]; a1=unit(np.cross(n1,up)); a2=np.cross(n1,a1); an=np.linspace(0,2*np.pi,21); prf=[(.0062,-.001),(.0062,.0008),(.0052,.0019),(.003,.0025),(.0004,.0027)]; me.grid(np.stack([c+n1*h+r*(np.cos(an)[:,None]*a1+np.sin(an)[:,None]*a2) for r,h in prf],1),np.zeros((21,5,2)),'M_metal','rivet')
kb=~(armW(b.W)>.05); finish(me,'Enzo_Apron',keys=kb,it=60)

d_=dict(sd_); d_['R']=b.unskin(CV,sd_['W'],1.); np.savez_compressed(HERE+'/work/Enzo_Shirt.npz',**d_)
