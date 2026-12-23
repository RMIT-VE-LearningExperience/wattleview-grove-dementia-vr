"""shoes2.py david [OUT.npz]: natural plain-toe derby after reference photos (last, cut leather parts, welt, midsole, rubber sole with lugs, stacked heel, round laces).
The last is made from an outline (plan) and a crown line (side), not from the foot: Unreal hides the foot. Leather has its own atlas (.64 m tile): work/shoe_atlas.npz -> shoe_tex.py."""
import sys; from tailor import *
from scipy.ndimage import gaussian_filter1d
from scipy.sparse.linalg import splu
who=sys.argv[1]; OUT=sys.argv[2] if len(sys.argv)>2 else HERE+f'/work/{who.capitalize()}_Shoes.npz'; b=Body(who); SOLE=.025; Z=np.array([0,0,1.])
V=b.V; bodyF=b.F
# foot frame of the left foot (as shoes.py)
sel=(V[:,0]>.03)&(V[:,2]<.22)&(np.arange(len(V))<b.nb); P=V[sel]; low=P[P[:,2]<.03]; hc=low[low[:,1]>low[:,1].max()-.05].mean(0); yb=low[:,1].max()-.72*np.ptp(low[:,1]); bc=low[abs(low[:,1]-yb)<.015]; bc=(bc.min(0)+bc.max(0))/2
fw=np.array([bc[0]-hc[0],bc[1]-hc[1],0]); fw=unit(fw); ac=np.array([-fw[1],fw[0],0]); ac=ac if ac[0]>0 else -ac
f0=(low@fw).min(); O=np.array([hc[0],hc[1],0]); O=O+fw*(f0-O@fw); O[2]=V[(V[:,2]<.05)&(np.arange(len(V))<b.nb),2].min()
loc=lambda p:np.stack([(p-O)@ac,(p-O)@fw,p[...,2]-O[2]],-1); wor=lambda q:O+q[...,0:1]*ac+q[...,1:2]*fw+q[...,2:3]*Z
fv=loc(V); L=np.ptp(low@fw); Fl=bodyF[np.isin(bodyF,np.where(sel)[0]).all(1)]; fN=-vnormals(fv,Fl); near=lambda q,rad=.05:nearest(q,fv,Fl,fN,rad); sc_=L/.2855
# ---------- the last. x + = outer side, y from the heel to the toe, z 0 = below the bare foot
LT=.303*sc_; YH=-.007
oc=np.array([(0,-.007),(.020,-.001),(.0325,.020),(.0345,.050),(.0335,.085),(.0375,.125),(.0455,.165),(.0498,.200),(.0475,.230),(.0385,.258),(.0215,.283),(-.0020,.2985),(-.0170,.303),(-.0310,.2965),(-.0430,.278),(-.0490,.250),(-.0500,.218),(-.0465,.185),(-.0395,.145),(-.0370,.105),(-.0370,.065),(-.0345,.025),(-.0210,.000)])*sc_
def ring(n):
    p=np.vstack([oc,oc[:1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; c=CubicSpline(s,p,bc_type='periodic')(np.linspace(0,s[-1],2400)[:-1])
    for k in range(2): c[:,k]=gaussian_filter1d(c[:,k],22,mode='wrap')
    c=np.roll(c,-np.argmin(c[:,1]),0); c=np.vstack([c,c[:1]]); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t0=a[np.argmax(c[:,1])]
    f=lambda fr,sd:np.stack([np.interp(fr*t0 if sd>0 else a[-1]-fr*(a[-1]-t0),a,c[:,k]) for k in(0,1)],-1); u=np.arange(n//2+1)/(n//2); return np.vstack([f(u,1),f(u,-1)[1:-1][::-1]]),f,c
N=144; E,Ef,Ec=ring(N); LT=E[:,1].max(); print('Q outline length',np.ptp(Ec[:,1]).round(4),'width',np.ptp(Ec[:,0]).round(4))
spring=lambda y:.0065*smooth01(y,.205,.310)**1.3
feather=lambda y:-.0040-.0060*smooth01(y,.085,.165)+spring(y)
iT=np.argmax(Ec[:,1]); eo=Ec[:iT+1]; ei=Ec[iT:][::-1]; xo=lambda y:np.interp(y,eo[:,1],eo[:,0]); xi=lambda y:np.interp(y,ei[:,1],ei[:,0])
crown=PchipInterpolator(np.array([.08,.110,.126,.143,.160,.177,.194,.211,.228,.246,.263,.276]),np.array([.140,.1090,.0935,.0800,.0700,.0620,.0555,.0505,.0468,.0436,.0406,.0372])+np.array([0,0,0,0,0,0,0,0,.0005,.001,.0012,.0014]))
Y0=.262
def top(y): # crown height; the end of the toe is an ellipse in side view
    y=np.asarray(y,float); e=np.clip((y-Y0)/(LT-Y0),0,1); return np.where(y<Y0,crown(np.minimum(y,.276)),feather(y)+(crown(np.minimum(y,.276))-feather(y))*(1-e**2.15)**(1/2.05))
ridge=lambda y:np.interp(y,[.10,.17,.22,.262,.303],[-.004,-.010,-.015,-.0165,-.0165])
def Hs(x,y): # height of the last over the plan
    r=ridge(y); a=np.where(x>r,xo(y)-r,r-xi(y)); u=np.clip(np.abs(x-r)/np.maximum(a,1e-5),0,1); p=np.interp(y,[.12,.18,.24,.30],[1.75,1.95,2.25,2.3]); z=feather(y); return z+(top(y)-z)*(1-u**p)**(1/np.interp(y,[.12,.18,.24],[1.75,1.95,2.15]))
u=np.r_[np.arange(N//2+1)/(N//2),1-np.arange(1,N-N//2)/(N-N//2)]; sg=np.r_[np.ones(N//2+1),-np.ones(N-N//2-1)]
psi=np.pi*PchipInterpolator([0,.18,.5,.75,1],[0,.22,.70,.90,1])(u)
# opening line
cy=.067*sc_; a_=.0350; bk=.0665; fr=.0600; T=np.c_[np.sin(psi)*a_*sg-.002,np.where(np.cos(psi)>0,cy-np.cos(psi)*bk,cy-np.cos(psi)*fr),np.interp(psi/np.pi,[0,.12,.35,.55,.75,1],[.067,.063,.052,.057,.075,.090])]
T[:,2]=.5*T[:,2]+.25*np.roll(T[:,2],1)+.25*np.roll(T[:,2],-1)
for _ in range(10):
    T[:,0]=np.clip(T[:,0],-.0445,.0340); pt,n,f,_b,sd=near(T,.08); n=n.copy(); n[:,2]=0; n=unit(n); bck=1-smooth01(psi/np.pi,.55,.8); T[:,:2]-=(n*np.clip(sd-.0055,-.01,.01)[:,None])[:,:2]*.7*bck[:,None]; T=.5*T+.25*np.roll(T,1,0)+.25*np.roll(T,-1,0)
kf=np.where(sg>0,smooth01(psi/np.pi,.55,.80),smooth01(psi/np.pi,.70,.90)); T[:,2]=T[:,2]*(1-kf)+Hs(T[:,0],np.maximum(T[:,1],.10))*kf
for _ in range(14): T=.5*T+.25*np.roll(T,1,0)+.25*np.roll(T,-1,0)
print('Q opening x',T[:,0].min().round(3),T[:,0].max().round(3),'y',T[:,1].min().round(3),T[:,1].max().round(3))
tn=unit(np.roll(E,-1,0)-np.roll(E,1,0)); outN=np.stack([tn[:,1],-tn[:,0]],1); outN*=np.sign((outN*(E-np.array([0,.5*L]))).sum(1).mean())
E3=np.c_[E,feather(E[:,1])]; out3=np.c_[outN,0*outN[:,:1]]; M=33; ND=500; t=np.linspace(0,1,ND)
def bz(P0,P1,P2,P3): q=t[None,:,None]; return (1-q)**3*P0[:,None]+3*(1-q)**2*q*P1[:,None]+3*(1-q)*q*q*P2[:,None]+q**3*P3[:,None]
dist=np.linalg.norm(T-E3,axis=1)[:,None]; GB=bz(E3,E3+Z*dist*.36+out3*.0045,T-Z*dist*.40+out3*np.interp(E[:,1],[0,.05,.15],[.0015,.0030,.004])[:,None],T)
q=(1-np.cos(t*np.pi/2))**1.15 # dense at the wall
xy=E[:,None]*(1-q[None,:,None])+T[:,None,:2]*q[None,:,None]; zh=Hs(xy[...,0],xy[...,1]); GH=np.dstack([xy,zh]); GH[:,-1]=T; h_=(GH[...,2]-E3[:,None,2]); GH+=out3[:,None]*(.0026*np.sin(np.pi*np.clip(h_/.034,0,1))**.8)[...,None]
w=np.where(sg>0,smooth01(u,.42,.62),smooth01(u,.50,.74))[:,None,None]
def arcs(G,m,g=lambda x:x):
    s=np.concatenate([np.zeros((len(G),1)),np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),1)],1); return np.stack([np.stack([np.interp(g(np.linspace(0,1,m))*s_[-1],s_,G[i,:,k]) for k in range(3)],1) for i,s_ in enumerate(s)])
G=arcs(GH,M)*w+arcs(GB,M)*(1-w)
def relax(G,k):
    for _ in range(k): H=G.copy(); H[:,1:-1]=.5*G[:,1:-1]+.125*(np.roll(G,1,0)+np.roll(G,-1,0))[:,1:-1]+.125*(G[:,2:]+G[:,:-2]); G=H
    return G
G=relax(G,5)
# flex of the ball: soft dents across the vamp
yy,xx=G[...,1],G[...,0]; hh=G[...,2]-feather(yy); am=smooth01(hh,.012,.036)
def normal(G): n=unit(np.cross(np.roll(G,-1,0)-np.roll(G,1,0),np.gradient(G,axis=1))); return n*np.sign((n*(G-np.array([0,.45*L,.02]))).sum(-1).mean())
G=G-normal(G)*(am*(.0007*np.exp(-((yy-(.2010+.8*(xx+.012)**2*4))/.0050)**2)+.0004*np.exp(-((yy-(.2150+.5*(xx+.02)**2*4))/.0040)**2)-.0003*np.exp(-((yy-.2085)/.004)**2)))[...,None]
NG=normal(G); NG[:,-1]=NG[:,-2]
for j_ in range(M-4,M): NG[:,j_]=unit(gaussian_filter1d(NG[:,j_],2.2,axis=0,mode='wrap'))
def S(th,t,off=0.):
    th=np.asarray(th,float)%N; t=np.clip(np.asarray(t,float),0,1)*(M-1); i=np.floor(th).astype(int)%N; a=(th-np.floor(th))[...,None]; j=np.minimum(np.floor(t).astype(int),M-2); c=(t-j)[...,None]
    f=lambda X:(1-a)*((1-c)*X[i,j]+c*X[i,j+1])+a*((1-c)*X[(i+1)%N,j]+c*X[(i+1)%N,j+1]); return f(G)+unit(f(NG))*np.broadcast_to(np.asarray(off,float)[...,None] if np.ndim(off) else off,th.shape+(1,))
# ---------- flat pattern of a grid piece with little distortion (ARAP), for the leather atlas
def flat(P,it=40):
    a,b_=P.shape[:2]; X=P.reshape(-1,3); I,J=np.meshgrid(np.arange(a-1),np.arange(b_-1),indexing='ij'); id=lambda x,y:x*b_+y; q=np.stack([id(I,J),id(I+1,J),id(I+1,J+1),id(I,J+1)],-1).reshape(-1,4); F=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])
    e1=X[F[:,1]]-X[F[:,0]]; e2=X[F[:,2]]-X[F[:,0]]; l=np.linalg.norm(e1,axis=1)+1e-9; x2=(e1*e2).sum(1)/l; y2=np.linalg.norm(np.cross(e1,e2),axis=1)/l+1e-9; R=np.zeros((len(F),3,2)); R[:,1,0]=l; R[:,2,0]=x2; R[:,2,1]=y2
    def cot(i,j,k): u_,v_=R[:,j]-R[:,i],R[:,k]-R[:,i]; return np.clip((u_*v_).sum(1)/(np.abs(cr2(u_,v_))+1e-12),.05,20)
    C=np.stack([cot(2,0,1),cot(0,1,2),cot(1,2,0)],1); n=len(X); Lp=coo_matrix((n,n)).tocsr()
    for k in range(3): i,j=F[:,k],F[:,(k+1)%3]; c=C[:,k]; Lp=Lp+coo_matrix((np.r_[c,c,-c,-c],(np.r_[i,j,i,j],np.r_[i,j,j,i])),shape=(n,n))
    Lp=Lp.tocsc(); lu=splu(Lp+coo_matrix(([1.],([0],[0])),shape=(n,n)).tocsc())
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).max(1))]; m_=b_//2; tt_=np.concatenate([np.zeros((a,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)],1); return X,F,R,C,lu,n
def solve(P,U0,it=60):
    X,F,R,C,lu,n=flat(P); U=U0.reshape(-1,2).copy()
    for _ in range(it):
        S_=np.zeros((len(F),2,2))
        for k in range(3): eu=U[F[:,(k+1)%3]]-U[F[:,k]]; er=R[:,(k+1)%3]-R[:,k]; S_+=C[:,k,None,None]*eu[:,:,None]*er[:,None,:]
        a_,b1,c_,d_=S_[:,0,0]+S_[:,1,1],S_[:,1,0]-S_[:,0,1],0,0; r=np.hypot(a_,b1)+1e-12; co,si=a_/r,b1/r; B=np.zeros((n,2))
        for k in range(3): i,j=F[:,k],F[:,(k+1)%3]; er=R[:,j*0+(k+1)%3] if 0 else R[:,(k+1)%3]-R[:,k]; g=C[:,k,None]*np.stack([co*er[:,0]-si*er[:,1],si*er[:,0]+co*er[:,1]],1); np.add.at(B,j,g); np.add.at(B,i,-g)
        U=lu.solve(B); U-=U.mean(0)
    st=[]; 
    for k in range(3): i,j=F[:,k],F[:,(k+1)%3]; st.append(np.linalg.norm(U[i]-U[j],axis=1)/(np.linalg.norm(X[i]-X[j],axis=1)+1e-9))
    print('Q flat stretch 2..98 %%: %.2f %.2f'%tuple(np.percentile(np.concatenate(st),[2,98]))); return U.reshape(U0.shape)
me=Mesh(); ATL=[]; TILE=.64
def arclen(P,ax): d=np.linalg.norm(np.diff(P,axis=ax),axis=2); return np.concatenate([np.zeros_like(d[:1]) if ax==0 else np.zeros_like(d[:,:1]),np.cumsum(d,ax)],ax)
def uvg(P,closed=False):
    Q=np.vstack([P,P[:1]]) if closed else P; return np.stack([arclen(Q,0).mean(1,keepdims=True)*np.ones(Q.shape[:2]),arclen(Q,1)],-1)
LE='M_shoe'
def leather(P,U,at,part,edge,flip=False,closed=False,kind=0):
    """U = flat pattern (m), at = place of its lower left corner in the atlas; edge = distance to the cut edge (m)"""
    U=U-U.reshape(-1,2).min(0)+np.array(at); assert U.min()>=0 and U.max()<=TILE,(part,U.min(),U.max()); print('Q atlas',part,U.reshape(-1,2).min(0).round(3),U.reshape(-1,2).max(0).round(3)); me.grid(P,U,LE,part,closed=closed,flip=flip); Q=np.vstack([P,P[:1]]) if closed else P; ATL.append((Q,U,np.broadcast_to(edge,Q.shape[:2]).copy(),kind))
def stitch(mid,side,part='stitch',wd=.0010,su=1.,mat='M_shoe_stitch',flip=False,up=None):
    """a strip of thread: mid (n,3), side = direction across"""
    q=np.stack([mid-side*wd/2,mid+side*wd/2],1); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]*su; me.grid(q,np.stack([np.stack([s,0*s],1),np.stack([s,0*s+.0009],1)],1),mat,part,flip=flip)
# ---------- vamp: one piece with the tongue base below the laces
th=np.linspace(N*.20,N*.80,int(N*.6)+1); tt=np.linspace(0,1,M); TH,TT=np.meshgrid(th,tt,indexing='ij'); P=S(TH,TT,0.)
U0=np.stack([P[...,0]*1.35,P[...,1]-.6*np.clip(.05-P[...,2],0,1)*smooth01(P[...,1],.26,.30)],-1); U=solve(P,U0); VU=U; leather(P,U,(.015,.015),'upper',9.,flip=True)
# ---------- quarters: front edge from the sole at the waist, forward to the throat, back along the laces
Ds=np.meshgrid(np.linspace(N*.10,N*.5,700),np.linspace(0,1,260),indexing='ij'); Dp=S(*Ds); Dth,Dt=[x.ravel() for x in Ds]; Dp=Dp.reshape(-1,3); GAP=.0072; YT=.1905
ew=np.array([(.1430,.0),(.1450,.006),(.1500,.016),(.1590,.028),(.1700,.0385),(.1800,.0465)]) # y, height above the feather
W_=[]; m=Dt<.75
for y_,z_ in ew: k=np.argmin((Dp[:,1]-y_)**2+(Dp[:,2]-feather(Dp[:,1])-z_)**2+9*(~m)); W_.append(Dp[k])
W_+= [np.array([.0145,.1875,0]),np.array([.0098,YT-.0012,0]),np.array([GAP+.0002,YT-.0068,0])]+[np.array([GAP+x,y_,0]) for x,y_ in((.0004,.176),(.0008,.164),(.0014,.150),(.0024,.137),(.0034,.1275))]
Cth=[];Ct=[]
for i,p in enumerate(W_): 
    k=np.argmin(((Dp-p)**2).sum(1)) if i<len(ew) else np.argmin(((Dp[:,:2]-p[:2])**2).sum(1)+9*(Dt<.3)); Cth.append(Dth[k]); Ct.append(Dt[k])
Ct=np.array(Ct); Cth=np.array(Cth); Ct[0]=0; Ct[-1]=1; k=np.r_[True,np.diff(np.maximum.accumulate(Ct))>1e-4]; edge=PchipInterpolator(Ct[k],Cth[k]); edT=lambda t:np.minimum(gaussian_filter1d(edge(np.linspace(0,1,401)),5,mode='nearest')[np.clip((np.asarray(t)*400).round().astype(int),0,400)],N/2-.4)
print('Q quarter edge t',Ct.round(2),'theta/N',(Cth/N).round(3))
TK=.0021; tq=np.unique(np.r_[np.linspace(0,.5,13),np.linspace(.5,.75,14),np.linspace(.75,1,10)]); eg=edT(tq); a=np.r_[np.linspace(0,.90,26)[:-1],.90,.94,.965,.982,.993,1.]; a=np.r_[-a[:0:-1],a]; TH=a[:,None]*eg[None]; TT=np.broadcast_to(tq,TH.shape)
P=S(TH,TT,0.); de=np.minimum(np.linalg.norm(P-P[-1:],axis=2),np.linalg.norm(P-P[:1],axis=2)); offq=TK-.0007*np.clip(1-de/.0011,0,1)**2; P=S(TH,TT,offq)
ua=arclen(P,0); U0=np.stack([ua[:,:]*0+(ua[:,3:4]-ua[len(a)//2,3]),arclen(P,1)],-1); U=solve(P,U0); leather(P,U,(.055,.36),'quarter',de)
for k,fl in((0,False),(-1,True)): # cut edge: own hard-edged strip
    A=P[k]; B=S(TH[k],TT[k],-.0004); q=np.stack([A,B],1); me.grid(q,uvg(q),'M_shoe_edge','quarter',flip=fl)
def alongedge(d,t2,sd,off): # points at the distance d inside the quarter edge
    e=edT(t2); A=S(sd*e,t2,off); tg=unit(np.gradient(A,axis=0)); n=unit(S(sd*(e-.5),t2,.01)-S(sd*(e-.5),t2,0)); inn=np.cross(tg,n); inn*=np.sign((inn*(S(sd*(e-2.5),t2,off)-A)).sum(1))[:,None]; X=A+inn*d; Pa=np.vstack([S(TH,TT,off).reshape(-1,3)]); return X,inn,n
tb=np.linspace(.012,.99,150); q=S(edT(tb),tb,0.); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; tb=np.interp(np.linspace(0,s[-1],150),s,tb)
# keep a point on the quarter surface
QG=np.stack(np.meshgrid(np.linspace(-1,1,520),np.linspace(0,1,300),indexing='ij'),-1).reshape(-1,2); Qp=S(QG[:,0]*edT(QG[:,1]),QG[:,1],TK); Qn=unit(Qp-S(QG[:,0]*edT(QG[:,1]),QG[:,1],TK-.001)); QK=cKDTree(Qp)
def onq(X,off): _,j=QK.query(X,6); n=unit(Qn[j].mean(1)); d=((X-Qp[j].mean(1))*n).sum(1); return X-n*(d-off)[:,None],n
for sd in(1,-1):
    for din in(.0024,.0044):
        X,inn,n=alongedge(din,tb,sd,TK); X,n=onq(X,.00022); 
        for _ in range(3): X[1:-1]=.5*X[1:-1]+.25*(X[2:]+X[:-2])
        stitch(X,inn,flip=sd>0,wd=.00095)
# back strap of the heel
a=np.linspace(-1,1,15); tq=np.linspace(0,1,17); wd=np.interp(tq,[0,.25,.6,1],[.0150,.0100,.0072,.0078]); hE=np.linalg.norm(S(np.array([1.]),np.array([.5]))-S(np.array([0.]),np.array([.5]))); TH=a[:,None]*(wd/hE)[None]; TT=np.broadcast_to(tq,TH.shape); P=S(TH,TT,TK+.0011-.0009*(np.abs(a)[:,None]>.99)); leather(P,solve(P,np.stack([arclen(P,0),arclen(P,1)],-1)),(.50,.54),'quarter',np.minimum((1-np.abs(a))[:,None]*wd[None],9))
for sd in(1,-1): q=S(sd*(wd-.0022)/hE,tq,TK+.0011+.0002); stitch(q,np.tile([1.,0,0],(len(tq),1)),flip=False,wd=.0009)
# ---------- eyelets and laces
rows=[]; tl=np.linspace(.3,1,800); el=edT(tl); yl=S(el,tl,0.)[:,1]
for y_ in np.linspace(.1795,.1330,5): rows.append(tl[np.argmin(abs(yl-y_)+9*(tl<Ct[8]-.02))])
EYE=.0072; ey=[]
def cord(c,r,k=8): c=np.asarray(c); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; c=CubicSpline(s,c)(np.linspace(0,s[-1],max(8,int(s[-1]/.0016)))); tube(me,c,r if np.ndim(r)==0 else np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(r)),r),'M_lace','lace',k=k)
RL=.00135
for t0 in rows:
    pr=[]
    for sd in(1,-1):
        X,inn,n=alongedge(EYE,np.array([t0-.01,t0,t0+.01]),sd,TK); X,n=onq(X[1:2],0.); p,n=X[0],n[0]; o=-inn[1]; o=unit(o-n*(o@n)); pr.append((p,n,o)); a2=np.cross(n,o); an=np.linspace(0,2*np.pi,17)[:-1]
        ringp=[p+(np.cos(an)[:,None]*o+np.sin(an)[:,None]*a2)*R+n*z for R,z in((.0031,.00005),(.0030,.0005),(.0025,.0008),(.0020,.0006),(.0017,-.0008))]; Pg=np.stack(ringp,1); me.grid(Pg,np.zeros((17,5,2)),'M_eyelet','eyelet',closed=True)
    ey.append(pr)
for i,pr in enumerate(ey):
    (p,n,o),(p2,n2,o2)=pr; c=[p-n*.0014-o*.0006,p+n*.0012+o*.0004]; fr=np.linspace(0,1,9)[1:-1]; nm=unit(n+n2); 
    for f in fr:
        x=p*(1-f)+p2*f; j=np.argmin(((Dp[:,1]-x[1])**2+(np.abs(Dp[:,0]+0)-abs(x[0]))**2)+9*(Dt<.3)); Xs=S(np.array([Dth[j]*(1 if x[0]>0 else -1)]),np.array([Dt[j]]),0.)[0]; x=x.copy(); z0=Xs[2]+(TK if f<.28 or f>.72 else .0009)+RL*1.02; x+=nm*max(0,(z0-x[2]))/max(nm[2],.4); c.append(x)
    c+= [p2+n2*.0012+o2*.0004,p2-n2*.0014-o2*.0006]; c=np.array(c); q=c[1:-1].copy(); 
    for _ in range(2): q[1:-1]=.6*q[1:-1]+.2*(q[2:]+q[:-2])
    c[1:-1]=q; cord(c,RL)
(p,n,o),(p2,n2,o2)=ey[-1]; up=unit(n+n2); m=(p+p2)/2; j=np.argmin((Dp[:,1]-m[1])**2+(Dp[:,0])**2+9*(Dt<.3)); m=m+up*max(0,(Dp[j]-m)@up)+up*(.0009+3.1*RL); f=np.array([0,1.,0]); f=unit(f-up*(f@up)); x=np.array([1.,0,0])
SP=np.vstack([S(*np.meshgrid(np.linspace(N*.1,N*.9,400),np.linspace(0,1,200),indexing='ij')).reshape(-1,3)]); SN=unit(S(*np.meshgrid(np.linspace(N*.1,N*.9,400),np.linspace(0,1,200),indexing='ij'),.001).reshape(-1,3)-SP); SK_=cKDTree(SP)
def drape(c,off):
    for _ in range(12):
        _,j=SK_.query(c); d=((c-SP[j])*SN[j]).sum(1); k=d<off; c=c.copy(); k[0]=k[-1]=False; c[k]+=SN[j][k]*(off-d[k])[:,None]; q=c.copy(); q[1:-1]=.6*c[1:-1]+.2*(c[2:]+c[:-2]); c=q
    return c
tube(me,np.array([m-x*.0036-up*.0004,m-x*.0022+up*.0002,m+up*.0004,m+x*.0022+up*.0002,m+x*.0036-up*.0004])+f*.0002,[.0016,.0024,.0026,.0024,.0016],'M_lace','lace',k=9)
cord([m-f*.0032-up*.0010,m-f*.0022+up*.0018,m+up*.0030,m+f*.0022+up*.0018,m+f*.0030-up*.0010],RL*1.05)
hq=TK+RL*1.15
for sd in(1,-1):
    lift=np.array([0,0,0]); 
    lp=np.array([[.0015,0,0],[.010,-.003,.004],[.022,-.002,.004],[.033,.006,.001],[.036,.014,-.002],[.029,.0165,-.001],[.016,.010,.001],[.006,.004,.0005],[.0012,.0008,-.0004]])*[1,1 if sd>0 else 1.08,1]
    c=CubicSpline(np.linspace(0,1,9),lp)(np.linspace(0,1,40)); c=m+c[:,:1]*sd*x+c[:,1:2]*f+c[:,2:3]*up; cord(drape(c,hq+.0004)[::2],RL)
    lp=np.array([[.0015,.001,0],[.008,.010,.002],[.0135,.024,.001],[.021,.036,-.002],[.031,.045,-.006]])*[1 if sd>0 else .93,1 if sd>0 else .9,1]
    c=CubicSpline(np.linspace(0,1,5),lp)(np.linspace(0,1,34)); c=m+c[:,:1]*sd*x+c[:,1:2]*f+c[:,2:3]*up; c=drape(c,hq); cord(c[::2],np.r_[np.full(17,RL),RL*.93,RL*.93])
# ---------- tongue above the opening
nt=17; xa=np.linspace(-1,1,nt); nr=16; rr=np.linspace(0,1,nr); y0,y1=.158,T[:,1][N//2]-.0115
hwid=np.interp(rr,[0,.5,.85,1],[.0165,.0190,.0195,.0175]); yy_=y0+(y1-y0)*rr[None]+.0045*xa[:,None]**4*smooth01(rr,.6,1.)[None]; xx_=ridge(yy_)+.0048+xa[:,None]*hwid[None]
Pg=np.stack([xx_,yy_,Hs(xx_,yy_)],-1); up_=1-smooth01(yy_,.108,.125); Pg[...,2]+=-.0038+.0050*up_*(1-.5*xa[:,None]**2); 
q=Pg.reshape(-1,3); pt,n,f_,_b,sd=near(q,.05); ds=np.where(f_>=0,np.clip(.0030-sd,0,.005),0).reshape(nt,nr)*(1-smooth01(yy_,.112,.126))
for _ in range(6): ds=np.maximum(ds,gaussian_filter1d(gaussian_filter1d(ds,2.,axis=0,mode='nearest'),2.,axis=1,mode='nearest'))
ds*=1-smooth01(yy_,.112,.128); print('Q tongue push max',ds.max().round(4),'y',y0,y1.round(4)); Pg=Pg+unit(np.array([0,.55,.83]))*ds[...,None]
nT=unit(np.cross(np.gradient(Pg,axis=0),np.gradient(Pg,axis=1))); nT*=np.sign(nT[...,1].mean()); inn=Pg-nT*.0024; ed=np.minimum((1-np.abs(xa))[:,None]*.018,(1-rr)[None]*.03)
leather(Pg,np.stack([arclen(Pg,0),arclen(Pg,1)],-1),(.42,.54),'tongue',ed); me.grid(inn,uvg(inn),'M_lining','tongue',flip=True)
for A,B in((Pg[:,-1],inn[:,-1]),(Pg[0],inn[0]),(Pg[-1],inn[-1])): q=np.stack([A,B],1); me.grid(q,uvg(q),'M_shoe_edge','tongue')
# ---------- topline: folded edge and lining
tp=S(np.arange(N),np.ones(N),0.); cn=np.array([0,cy]); NT=NG[:,-1]; R_=[tp+NT*TK,tp+NT*(TK+.0002)+Z*.0008,tp+NT*TK*.45+Z*.0022,tp-NT*.0008+Z*.0020,tp-NT*.0024+Z*.0006,tp-NT*.0030-Z*.004,tp-NT*.0026-Z*.013,tp-NT*.0018-Z*.028]; Pg=np.stack(R_,1)
leather(Pg[:,:5],uvg(Pg[:,:5],True),(.02,.62),'topline',np.array([0,.001,.002,.001,.0])[None],closed=True); me.grid(Pg[:,4:],uvg(Pg[:,4:],True),'M_lining','lining',closed=True)
X=S(np.linspace(-.5,.5,161)*2*edT(.93),np.full(161,.93),TK+.0002); X2=S(np.linspace(-.5,.5,161)*2*edT(.93),np.full(161,.95),TK+.0002); stitch(X,unit(X2-X),wd=.0009)
# ---------- welt, midsole, rubber sole, heel
NS=N*2; Es,Efs,_=ring(NS); tn=unit(np.roll(Es,-1,0)-np.roll(Es,1,0)); oN=np.stack([tn[:,1],-tn[:,0]],1); oN*=np.sign((oN*(Es-np.array([0,.5*L]))).sum(1).mean())
for k in(0,1): oN[:,k]=gaussian_filter1d(oN[:,k],4,mode='wrap')
oN=unit(oN); ys=Es[:,1]; fz=feather(ys); ww=.0033+.0030*smooth01(ys,.075,.135); rz=lambda o,z,E_=Es,n_=oN:np.c_[E_+n_*np.broadcast_to(o,len(E_))[...,None],np.broadcast_to(z,len(E_))]
wz=fz+.0006; WT=.0032; MT=.0026
wn=.00025*np.cos(np.arange(NS)*np.pi) # small teeth of the welt wheel
A=[rz(-.006,wz+.0010),rz(.0008,wz+.0008),rz(.0016,wz+.0001),rz(ww-.0011,wz+.0002),rz(ww-.0003,wz-.0003),rz(ww,wz-.0010),rz(ww,wz-WT+.0004),rz(ww-.0007,wz-WT)]; q=np.stack(A,1); me.grid(q,uvg(q,True),'M_welt','welt',closed=True,flip=True)
mid=rz(ww*.60,wz+.00050); mid=np.vstack([mid,mid[:1]]); stitch(mid,np.vstack([np.c_[oN,0*ys],np.r_[oN[0],0][None]]),wd=.0014,su=.68,mat='M_welt_stitch',flip=True)
mz=wz-WT; A=[rz(ww-.0009,mz+.0002),rz(ww-.0001,mz-.0004),rz(ww+.0001,mz-MT+.0005),rz(ww-.0007,mz-MT)]; q=np.stack(A,1); me.grid(q,uvg(q,True),'M_midsole','welt',closed=True,flip=True)
# rubber: stations along the outline, pairs left and right, so that the grooves go across
HB=.292*0+.083*sc_ # front of the heel block
half=np.linspace(0,1,2000); hy=(Efs(half,1)[:,1]+Efs(half,-1)[:,1])/2; per=np.r_[0,np.cumsum(np.linalg.norm(np.diff((Efs(half,1)+Efs(half,-1)*[-1,1])/2,axis=0),axis=1))]
st=[];lug=[]; p0=np.interp(HB,hy,half); s0=np.interp(p0,half,per); s1=per[-1]-.004; s=s0; 
while s<s1-.002: e=min(s+.0088,s1); st+=[s,s+.0007,e-.0007,e]; lug+=[0,1,1,0]; st+=[e+.0013] if e<s1 else []; lug+=[0] if e<s1 else []; s=e+.0026
fr_=np.interp(st,per,half); lug=np.array(lug,float); ns=len(st)
bot=lambda y:-SOLE+.9*spring(y); shk=lambda y:.0085*(1-smooth01(y,.115,.165)) # the waist does not touch the floor
def sideN(fr,sd): d=(Efs(np.clip(fr+.004,0,1),sd)-Efs(np.clip(fr-.004,0,1),sd)); d=unit(d); n=np.stack([d[:,1],-d[:,0]],1)*sd; return n
S_=[]
for sd in(1,-1):
    e=Efs(fr_,sd); n=sideN(fr_,sd); y_=e[:,1]; o=.0033+.0030*smooth01(y_,.075,.135); top_z=feather(y_)+.0006-WT-MT; bz_=bot(y_)+shk(y_); bz_=np.minimum(bz_,top_z-.0030); g=(1-lug); c=lambda o_,z_:np.c_[e+n*np.broadcast_to(o_,ns)[:,None],np.broadcast_to(z_,ns)]
    mzz=top_z-(top_z-bz_)*.42; S_.append([c(o-.0010,top_z+.0002),c(o+.0004,top_z-.0006),c(o+.0005,mzz),c(o+.0004-.0026*g,mzz-.0004-.0002*g),c(o+.0001-.0028*g,bz_+.0008+.0*g),c(o-.0009-.0024*g,bz_+.0022*g),c(o-.016,bz_+.0026*g)])
    q=np.stack(S_[-1],1); me.grid(q,uvg(q),'M_sole','sole',flip=sd<0)
q=np.stack([S_[0][-1]*(1-w_)+S_[1][-1]*w_ for w_ in np.linspace(0,1,7)],1); 
q[:,1:-1,2]+=.0013*(np.abs(((np.arange(5)+1)%2))-.0)[None]*0; me.grid(q,q[...,:2],'M_sole','sole')
q=np.stack([S_[0][k][-1]*(1-w_)+S_[1][k][-1]*w_ for k in range(6) for w_ in(0,.5,1)],0).reshape(6,3,3); me.grid(q,q[...,:2],'M_sole','sole')
# upper face over the waist and the heel seat is closed by the midsole ring; heel block of layers and a rubber top piece
hf=np.linspace(0,p0,26); hr=np.vstack([Efs(hf,-1)[::-1],Efs(hf,1)[1:]]); hn_=np.vstack([sideN(hf,-1)[::-1],sideN(hf,1)[1:]]); hn_[25]=[0,-1]; hn_=unit(gaussian_filter1d(hn_,1.2,axis=0)); fA,fB=hr[-1]+hn_[-1]*.0033,hr[0]+hn_[0]*.0033; w_=np.linspace(0,1,14)[1:-1]; fro=fA*(1-w_)[:,None]+fB*w_[:,None]; fro[:,1]-=.0045*np.sin(np.pi*w_)
def hring(o,z): a=hr+hn_*(.0033+o); f=fro.copy(); f[:,1]+=o; p=np.vstack([a,f]); return np.c_[p,np.broadcast_to(z,len(p))]
nh=len(hr)+len(fro); hz=np.r_[feather(hr[:,1]),np.full(len(fro),feather(HB))]+.0006-WT-MT; zb=-SOLE+.0062
def loopgrid(R,mat): q=np.stack(R,1); me.grid(q,uvg(q,True),mat,'heel',closed=True,flip=False)
nl=3; lv=[hz+.0002-(hz-zb)*k/nl for k in range(nl+1)]
for k in range(nl): loopgrid([hring(-.0003-.0004*k,lv[k]),hring(.0002-.0004*k,lv[k]-.0004),hring(.0000-.0004*k,lv[k+1]+.0004),hring(-.0005-.0004*k,lv[k+1])],'M_heel')
loopgrid([hring(-.0016,zb+.0002),hring(-.0008,zb-.0003),hring(-.0009,-SOLE+.0010),hring(-.0019,-SOLE)],'M_sole')
R=hring(-.0019,-SOLE); na=len(hr); hf_=na//2; A=R[:hf_+1]; B=R[hf_:na][::-1]; q=np.stack([A*(1-w)+B*w for w in np.linspace(0,1,5)],1); me.grid(q,q[...,:2],'M_sole','heel'); c=np.vstack([R[na-1:],R[:1]]); q=np.stack([c,np.linspace(R[na-1],R[0],len(c))],1); me.grid(q,q[...,:2],'M_sole','heel')
# seat: closes the shoe between the upper and the sole
q=np.stack([E3-out3*.004+Z*.0005,np.c_[E*0+np.c_[(xo(E[:,1])+xi(E[:,1]))/2,E[:,1]],E3[:,2]+.0005]],1); me.grid(q,uvg(q,True),'M_lining','sole',closed=True)
# ---------- sock: clean rings round the ankle
zz=np.linspace(.040,.138,14); K_=56; aa=2*np.pi*np.arange(K_)/K_; dr=np.stack([np.sin(aa),-np.cos(aa)],1); Rg=[]
Pf=fv[sel]; 
for z_ in zz:
    s_=Pf[(abs(Pf[:,2]-z_)<.007)&(Pf[:,1]<np.interp(z_,[.04,.09,.12],[.118,.118,.2]))][:,:2]; c=(s_.max(0)+s_.min(0))/2; h=(s_@dr.T).max(0)-c@dr.T; h=gaussian_filter1d(h,1.,mode='wrap'); hd=np.gradient(np.r_[h[-1],h,h[0]])[1:-1]/aa[1]; Rg.append(np.c_[c+h[:,None]*dr+hd[:,None]*np.stack([np.cos(aa),np.sin(aa)],1),np.full(K_,z_)])
Rg=gaussian_filter1d(np.array(Rg),1.2,axis=0,mode='nearest').transpose(1,0,2); cR=Rg.mean(0,keepdims=True); d=Rg-cR; d[...,2]=0; Rg=Rg+unit(d)*.0012
# the sock stays inside the opening of the shoe (Unreal hides the foot)
c0=np.array([-.006,cy]); q=T[:,:2]-c0; o_=np.argsort(np.arctan2(q[:,1],q[:,0])); an=np.arctan2(q[:,1],q[:,0])[o_]; rd=np.linalg.norm(q,axis=1)[o_]-.0042; q=Rg[...,:2]-c0; a_s=np.arctan2(q[...,1],q[...,0]); lim=np.interp(a_s,an,rd,period=2*np.pi); r_=np.linalg.norm(q,axis=-1); wk=1-smooth01(Rg[...,2],.078,.115); rn=np.minimum(r_,lim)*wk+r_*(1-wk); print('Q sock in by',(r_-rn).max().round(4)); Rg[...,:2]=c0+q*((rn-.0045*smooth01(Rg[...,2],.062,.085))/r_)[...,None];   # a little narrower above the shoe: the trousers must not touch it in the walk
u_=uvg(Rg,True); me.grid(Rg,u_,'M_sock','sock',closed=True)
m=me.done(); F=m['F']
Vl=m['V']; left=wor(Vl); O2=O*np.array([-1,1,1]); acR=ac*np.array([-1,1,1]); fwR=fw*np.array([-1,1,1]); right=O2+Vl[:,:1]*acR+Vl[:,1:2]*fwR+Vl[:,2:3]*Z
FR=F.copy(); q=F[:,3]>=0; FR[q]=F[q][:,::-1]; FR[~q]=np.c_[F[~q][:,2::-1],-np.ones((~q).sum(),int)]; UR=m['U'].copy(); UR[q]=m['U'][q][:,::-1]; UR[~q,:3]=m['U'][~q][:,2::-1]
FR=np.where(FR>=0,FR+len(Vl),-1); Vw=np.vstack([left,right]); part=np.r_[m['part'],m['part']]; Wg=np.zeros((len(Vw),len(b.bn))); ballf=loc(b.j('ball_l')[None])[0][1]; fc=np.r_[Vl[:,1],Vl[:,1]]; wb=smooth01(fc,ballf-.034,ballf+.030)
for i,S0 in enumerate('lr'): k=slice(i*len(Vl),(i+1)*len(Vl)); Wg[k,b.ix['foot_'+S0]]=1-wb[k]; Wg[k,b.ix['ball_'+S0]]=wb[k]
sk=part=='sock'; Wg[sk]=cloth_weights(b,Vw[sk],0.,k=12)
d=dict(R=Vw,F=np.vstack([F,FR]),U=np.vstack([m['U'],UR]),M=np.r_[m['M'],m['M']],mats=m['mats'],W=top4(Wg),bones=np.array(b.bn),part=part,comp=np.r_[m['comp'],m['comp']+m['comp'].max()+1]); d=orient(d,b); np.savez_compressed(OUT,**d)
AT={}; 
for i,(P,U,e,k) in enumerate(ATL): AT.update({f'P{i}':P,f'U{i}':U,f'E{i}':e})
np.savez_compressed(HERE+'/work/shoe_atlas.npz',n=len(ATL),tile=TILE,**AT)
print('Q tris',len(tris(d['F'])),'lowest z',(Vw[:,2].min()-O[2]).round(4),'mats',list(m['mats']))
