"""shoes.py WHO(david|enzo): python shoes.py david -> work/David_Shoes.npz (rest pose). Leather lace-up (David) or loafer (Enzo) around the bare foot."""
import sys; from tailor import *
who=sys.argv[1]; style='derby' if who=='david' else 'loafer'; b=Body(who); SOLE=.025
V=b.V; bodyF=b.F
# foot frame from the left foot
sel=(V[:,0]>.03)&(V[:,2]<.22)&(np.arange(len(V))<b.nb); P=V[sel]; low=P[P[:,2]<.03]; hc=low[low[:,1]>low[:,1].max()-.05].mean(0); yb=low[:,1].max()-.72*np.ptp(low[:,1]); bc=low[abs(low[:,1]-yb)<.015]; bc=(bc.min(0)+bc.max(0))/2
fw=np.array([bc[0]-hc[0],bc[1]-hc[1],0]); fw=unit(fw); ac=np.array([-fw[1],fw[0],0]); ac=ac if ac[0]>0 else -ac  # ac = to the outer side
f0=(low@fw).min(); O=np.array([hc[0],hc[1],0]); O=O+fw*(f0-O@fw); O[2]=V[(V[:,2]<.05)&(np.arange(len(V))<b.nb),2].min()
loc=lambda p:np.stack([(p-O)@ac,(p-O)@fw,p[...,2]-O[2]],-1); wor=lambda q:O+q[...,0:1]*ac+q[...,1:2]*fw+q[...,2:3]*np.array([0,0,1.])
Fl=bodyF[np.isin(bodyF,np.where(sel)[0]).all(1)]; fv=loc(V); L=np.ptp(low@fw); print('Q',who,'foot length',L.round(4),'toe out deg',np.degrees(np.arctan2(fw[0],-fw[1])).round(1))
fN=-vnormals(fv,Fl); near=lambda q,rad=.05:nearest(q,fv,Fl,fN,rad)
from scipy.ndimage import gaussian_filter1d
fs=np.linspace(.002,L-.002,72); fp=q0=loc(P); K_=48; aa=2*np.pi*np.arange(K_)/K_; dr=np.stack([np.cos(aa),np.sin(aa)],1); HL=np.zeros((len(fs),K_,3))
for i,f_ in enumerate(fs):
    s_c=q0[(abs(q0[:,1]-f_)<.005)&(q0[:,2]<.105)][:,[0,2]]; c=(s_c.max(0)+s_c.min(0))/2; h=(s_c@dr.T).max(0)-c@dr.T   # support function
    for _ in range(1): h=.5*h+.25*np.roll(h,1)+.25*np.roll(h,-1)
    # hull corner points from the support function
    hd=(np.roll(h,-1)-np.roll(h,1))/(2*aa[1]); HL[i]=np.c_[c[0]+h*dr[:,0]-hd*dr[:,1],np.full(K_,f_),c[1]+h*dr[:,1]+hd*dr[:,0]]
HL=gaussian_filter1d(HL,1.6,axis=0,mode='nearest'); hf=[]
for i in range(len(fs)-1):
    for j in range(K_): a_,b_,c_,d_=i*K_+j,i*K_+(j+1)%K_,(i+1)*K_+(j+1)%K_,(i+1)*K_+j; hf+=[(a_,c_,b_),(a_,d_,c_)]
HV_=np.vstack([HL.reshape(-1,3),HL[0].mean(0),HL[-1].mean(0)]); n_=len(HV_); hf+=[((j+1)%K_,n_-2,j) for j in range(K_)]+[((len(fs)-1)*K_+j,n_-1,(len(fs)-1)*K_+(j+1)%K_) for j in range(K_)]; hf=np.array(hf); hn=vnormals(HV_,hf); 
if ((HV_-HV_.mean(0))*hn).sum()<0: hf=hf[:,::-1]; hn=-hn
nearH=lambda q,rad=.05:nearest(q,HV_,hf,hn,rad)
# plan outline: outer and inner half widths along the foot
q=loc(P); ss=np.linspace(.06,.94,16)*L; lo=q[q[:,2]<.045]; W=np.array([[lo[abs(lo[:,1]-s)<.010][:,0].max(),-lo[abs(lo[:,1]-s)<.010][:,0].min()] for s in ss])
TOE=.018 if style=='derby' else .013; HEEL=.006; LT=L+TOE
fo=PchipInterpolator(np.r_[-HEEL,ss,LT],np.r_[0,W[:,0],0]); fi_=PchipInterpolator(np.r_[-HEEL,ss,LT],np.r_[0,W[:,1],0])
# a clean last: few control widths, taken from the foot, with a round toe
def side(k):
    w=lambda s:np.interp(s*L,ss,W[:,k])
    g=.0035; c=[(.0+.10,w(.10)+g*.6),(.22,w(.22)+g*.3),(.42,w(.42)+(.004 if k==0 else .009)),(.62,w(.62)+g*.4),(.74,w(.74)+g*.2),(.86,w(.86)*.99+g)]
    return c
def outline(n):
    A=side(0); B=side(1); ce=(A[-1][1]-B[-1][1])/2
    pts=[(0-.0,-HEEL)]+[(x,s*L) for s,x in A]+[(ce+.020,LT-.0075),(ce+.0,LT),(ce-.022,LT-.0055)]+[(-x,s*L) for s,x in B[::-1]]; p=np.array(pts); p=np.vstack([p,p[:1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.5)]
    c=CubicSpline(s,p,bc_type='periodic')(np.linspace(0,s[-1],800)); for_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t0=for_[np.argmax(c[:,1])]
    # index 0 = heel, n/2 = toe tip
    t=np.r_[np.linspace(0,t0,n//2+1),np.linspace(t0,for_[-1],n-n//2+1)[1:-1]]; return np.stack([np.interp(t,for_,c[:,k]) for k in(0,1)],1)
N=96; E=outline(N); s_=E[:,1]/L
def feather(s): # height of the edge between upper and sole: heel higher than ball
    return -.0045-.0085*smooth01(s,.30,.55)+.0025*smooth01(s,.85,1.1)
# opening
cen=np.array([.0,.235*L]) if style=='derby' else np.array([0,.27*L]); u=np.r_[np.arange(N//2+1)/(N//2),1-np.arange(1,N-N//2)/(N-N//2)]; sg=np.r_[np.ones(N//2+1),-np.ones(N-N//2-1)]
g=PchipInterpolator([0,.18,.5,.75,1],[0,.22,.72,.91,1]) if style=='derby' else PchipInterpolator([0,.18,.5,.75,1],[0,.20,.66,.88,1]); psi=np.pi*g(u)
if style=='derby': zt=np.interp(psi/np.pi,[0,.12,.35,.55,.8,1],[.070,.066,.050,.053,.078,.088]); 
else: zt=np.interp(psi/np.pi,[0,.12,.35,.55,.8,1],[.062,.059,.044,.044,.060,.071])
def ellipse(ps): # wanted opening in plan: half width a, back and front reach
    a=.036; bk=cen[1]+HEEL*.2; fr=(.205 if style=='derby' else .30)*L; x=np.sin(ps)*a; y=np.where(np.cos(ps)>0,-np.cos(ps)*bk,-np.cos(ps)*fr); return np.stack([x,y],-1)
el=ellipse(psi); el[:,0]*=sg; zt=.5*zt+.25*np.roll(zt,1)+.25*np.roll(zt,-1); T=np.c_[el+cen,zt]
def out(q,d,rounds=1):
    for _ in range(rounds): pt,n,f,_b,sd=near(q); m=(f>=0)&(sd<d); q=q.copy(); q[m]+=(n*(d-sd)[:,None])[m]
    return q
for _ in range(14): # the opening goes to the skin + 5 mm and stays an even loop
    pt,n,f,_b,sd=near(T,.08); n=n.copy(); n[:,2]=0; n=unit(n); T[:,:2]-=(n*np.clip(sd-.0055,-.01,.01)[:,None])[:,:2]*.7; K=.5*T+.25*np.roll(T,1,0)+.25*np.roll(T,-1,0); T=K
print('Q opening x',T[:,0].min().round(3),T[:,0].max().round(3),'y',T[:,1].min().round(3),T[:,1].max().round(3))
front=smooth01(psi/np.pi,.45,.95)[:,None]; outw=unit(np.c_[E-np.array([.0,.45*L])*0-np.stack([0*E[:,1],np.clip(E[:,1],.12*L,.80*L)],1),0*E[:,:1]]); Z=np.array([0,0,1.]); E3=np.c_[E,feather(s_)]
h1=np.interp(s_,[0,.3,.6,.8,1.05],[.034,.028,.036,.043,.047]); h1=np.where(front[:,0]>.5,h1,h1); dist=np.linalg.norm(T-E3,axis=1)[:,None]
P0=E3; P1=E3+Z*h1[:,None]+outw*np.interp(s_,[0,.2,.45,.7,1.05],[.004,.003,.002,.003,.0045])[:,None]
slope=math.radians(27 if style=='derby' else 21); toT=unit(P1-T); dT=unit((1-front)*(np.array([0,0,-1.])+.12*outw)+front*unit(.35*unit(np.c_[np.sin(psi)*sg*1.0,-np.cos(psi),0*psi])*np.array([1,1,0])+.65*toT+np.array([0,0,.20])))
P2=T+dT*dist*.38
M=21; t=np.linspace(0,1,M); 
def bzr(P0,P1,P2,P3,t): t=np.asarray(t)[...,None]; return (1-t)**3*P0+3*(1-t)**2*t*P1+3*(1-t)*t*t*P2+t**3*P3
G=np.stack([bzr(P0,P1,P2,T,np.full(N,x)) for x in t],1)  # N,M,3
def relax(G,k,keep=(1,1),ka=.5):
    for _ in range(k):
        H=G.copy(); H[:,1:-1]=.5*G[:,1:-1]+.125*(np.roll(G,1,0)+np.roll(G,-1,0))[:,1:-1]+.125*(G[:,2:]+G[:,:-2]); G=H
    return G
def normal(G): n=unit(np.cross(np.roll(G,-1,0)-np.roll(G,1,0),np.gradient(G,axis=1))); return n*np.sign((n*(G-np.array([0,.45*L,.02]))).sum(-1).mean())
pt,n,f,_b,sd=nearH(G.reshape(-1,3),.03); sd=np.where(f>=0,sd,.03).reshape(N,M); print('Q before: clearance by the foot, mm: rows from sole to opening',(sd.min(0)*1000).round(1),'at',s_[sd.argmin(0)].round(2))
for it in range(12): # stay outside of the foot, evenly
    pt,n,f,_b,sd=nearH(G.reshape(-1,3),.03); need=np.where(f>=0,np.clip(.0032-sd,0,.010),0).reshape(N,M); need[:,-1]=0; nn=normal(G); e=need
    for sig in(1.0,2.0,3.0): e=np.maximum(need,gaussian_filter1d(gaussian_filter1d(e,sig,axis=0,mode='wrap'),sig*.6,axis=1,mode='nearest')*1.25)
    e[:,0]=0; e[:,1]*=.6; G=G+nn*e[...,None]*.6; G=relax(G,1)
pt,n,f,_b,sd=nearH(G.reshape(-1,3),.03); print('Q foot clearance min mm',np.nanmin(sd)*1000)
# no skin through the leather: push the last out where a real point of the foot is near
fvx=fv[sel&(fv[:,2]>.004)&(fv[:,2]<.06)&(fv[:,1]>.70*L)]; ii=np.arange(N*M).reshape(N,M); a_,b_,c_,d_=[x.ravel() for x in(ii[:,:-1],np.roll(ii,-1,0)[:,:-1],np.roll(ii,-1,0)[:,1:],ii[:,1:])]; GF=np.vstack([np.stack([a_,b_,c_],1),np.stack([a_,c_,d_],1)])
for it in range(14):
    nn=normal(G); pt,n_o,f,bc_,sd=nearest(fvx,G.reshape(-1,3),GF,nn.reshape(-1,3),.03); k=(f>=0)&(sd>-.0030)&(sd<.006); amt=np.where(k,np.clip(sd+.0030,0,.01),0); e=np.zeros(N*M); np.maximum.at(e,GF[f[k],np.argmax(bc_[k],1)],amt[k]); e=e.reshape(N,M); nd=e.copy()
    if it==0 or it==13: print('Q foot points out of the leather',(sd[f>=0]>-.001).sum(),'worst mm',np.nanmax(np.where(f>=0,sd,np.nan))*1000)
    e=np.maximum(nd,gaussian_filter1d(gaussian_filter1d(nd,2.,axis=0,mode='wrap'),1.6,axis=1)*4); e=gaussian_filter1d(gaussian_filter1d(e,1.5,axis=0,mode='wrap'),1.2,axis=1); e[:,0]=0; e[:,-1]=0; G=relax(G+nn*e[...,None],1 if it<10 else 0)
if style=='loafer': # the opening is one clean loop: take the points out of its front
    top_=G[:,-1].copy()
    for _ in range(3): top_=gaussian_filter1d(top_,4.,axis=0,mode='wrap'); top_=out(top_,.0040,1)
    top_=gaussian_filter1d(top_,2.5,axis=0,mode='wrap'); D_=(top_-G[:,-1])*front**.5; G=G+D_[:,None]*smooth01(np.arange(M),M-11,M-1)[None,:,None]
NG=normal(G); NG[:,-1]=NG[:,-2]
for j_ in range(M-4,M): NG[:,j_]=unit(gaussian_filter1d(NG[:,j_],2.2,axis=0,mode='wrap'))
def S(th,t,off=0.): # surface: th in index units 0..N, t 0..1
    th=np.asarray(th,float)%N; t=np.clip(np.asarray(t,float),0,1)*(M-1); i=np.floor(th).astype(int)%N; a=(th-np.floor(th))[...,None]; j=np.minimum(np.floor(t).astype(int),M-2); c=(t-j)[...,None]
    f=lambda X:(1-a)*((1-c)*X[i,j]+c*X[i,j+1])+a*((1-c)*X[(i+1)%N,j]+c*X[(i+1)%N,j+1]); return f(G)+unit(f(NG))*np.broadcast_to(np.asarray(off,float)[...,None] if np.ndim(off) else off,th.shape+(1,))
me=Mesh()
def arclen(P,ax): d=np.linalg.norm(np.diff(P,axis=ax),axis=2); return np.concatenate([np.zeros_like(d[:1]) if ax==0 else np.zeros_like(d[:,:1]),np.cumsum(d,ax)],ax)
def uvg(P,closed=False):
    Q=np.vstack([P,P[:1]]) if closed else P; return np.stack([arclen(Q,0).mean(1,keepdims=True)*np.ones(Q.shape[:2]),arclen(Q,1)],-1)
def patch(th,t,off,mat,part='upper',flip=False): P=S(th,t,off); me.grid(P,uvg(P),mat,part,flip=flip); return P
OUT=True # orientation: +theta x +t ; checked below
LE='M_leather' if style=='derby' else 'M_leather_dark'
if style=='derby':
    # vamp: front half of the surface, one layer, goes under the quarters
    th=np.linspace(N*.20,N*.80,61); tt=np.r_[0,.03,.07,.12,.18,.25,.32,.40,.48,.56,.64,.72,.80,.88,.94,1]; TH,TT=np.meshgrid(th,tt,indexing='ij'); patch(TH,TT,0.,LE)
    # toe cap line: a fine double row of stitches is added below
    gap=.0085
    # quarter edge: from the sole at the waist up, forward round corner, then along the lace gap to the opening
    qx=lambda t:S(np.linspace(N*.3,N*.5,400),np.full(400,t))[:,0]
    def edge(sd):
        te=[];ths=[]
        for t in np.linspace(0,1,34):
            X=S(np.linspace(N*.25,N*.5,300),np.full(300,t)); tl=np.linspace(N*.25,N*.5,300); k=np.argmax(X[:,0]<gap+.002*smooth01(1-t,0,.5)) if (X[:,0]<gap+.002*smooth01(1-t,0,.5)).any() else 299; lace=tl[k]
            te.append(t); ths.append(lace)
        ths=np.array(ths); te=np.array(te); base=N*np.interp(te,[0,.15,.3,.45,.56],[.262,.268,.283,.318,.375]); m=smooth01(te,.50,.63); r=base*(1-m)+ths*m; return te,r
    te,r=edge(1); 
    tt=np.r_[0,.04,.09,.15,.22,.29,.36,.42,.47,.51,.54,.57,.60,.63,.67,.72,.78,.84,.90,.95,1]; eg=np.interp(tt,te,r); a=np.r_[np.linspace(0,.86,16),.91,.95,.975,.99,1.0]; a=np.r_[-a[:0:-1],a]; TH=a[:,None]*eg[None]; TT=np.broadcast_to(tt,TH.shape); off=np.where(abs(a)>.995,.0018,.0025)[:,None]*np.ones_like(TT); P=S(TH,TT,off); lp=[S(TH[k][None],TT[k][None],-.0002) for k in(0,-1)]; P=np.vstack([lp[0],P,lp[1]]); me.grid(P,uvg(P),LE,'quarter')
    for sd in(1,-1):
        # stitches: double row along the quarter edge
        for din in(.0028,.0050):
            t2=np.linspace(.03,.985,60); e2=np.interp(t2,te,r); A=S(sd*e2,t2,.0025); B=S(sd*(e2-1.2),t2,.0025); d=din/np.linalg.norm(A-B,axis=1)*1.2; mid=S(sd*(e2-d),t2,.0027); mid2=S(sd*(e2-d-.0009/np.linalg.norm(A-B,axis=1)*1.2),t2,.0027); q=np.stack([mid,mid2],1); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]; me.grid(q,np.stack([np.stack([s,0*s],1),np.stack([s,0*s+.0009],1)],1),'M_shoe_stitch','stitch',flip=sd>0)
    # eyelets and laces
    rows=np.array([.655,.735,.815,.895,.965]); ey=[]
    for t0 in rows:
        for sd in(1,-1):
            e=np.interp(t0,te,r); A=S(sd*e,t0,.0025); B=S(sd*(e-1.),t0,.0025); d=.0088/np.linalg.norm(A-B); p=S(sd*(e-d),t0,.0027); n=unit(S(sd*(e-d),t0,.01)-S(sd*(e-d),t0,.0)); ey.append((p,n,unit(A-B)))
            a1=unit(np.cross(n,[0,1,0.])); a2=np.cross(n,a1); an=np.linspace(0,2*np.pi,13)[:-1]; ring=[p+(np.cos(an)[:,None]*a1+np.sin(an)[:,None]*a2)*R+n*z for R,z in((.0027,-.0006),(.0025,.0006),(.0017,.0007),(.0013,-.0009))]; Pg=np.stack(ring,1); me.grid(Pg,np.zeros((13,4,2)),'M_lace','eyelet',closed=True)
    for i in range(len(rows)):
        (p,n,o),(p2,n2,o2)=ey[2*i],ey[2*i+1]; m=(p+p2)/2; nm=unit(n+n2); h=[p-n*.002,p+n*.0012,p+o*.004+n*.0018,m+nm*.0024,p2+o2*.004+n2*.0018,p2+n2*.0012,p2-n2*.002]; s=np.linspace(0,1,len(h)); c=CubicSpline(s,np.array(h))(np.linspace(0,1,15)); tube(me,c,.00115,'M_lace','lace',k=5,flat=1.0)
    # bow
    (p,n,o),(p2,n2,o2)=ey[-2],ey[-1]; m=(p+p2)/2+unit(n+n2)*.0040; up=unit(n+n2); f=np.array([0,1.,0]); f=unit(f-up*(f@up)); x=np.array([1.,0,0])
    tube(me,np.array([m-x*.0035,m-x*.0015+up*.0012,m+x*.0015+up*.0012,m+x*.0035]),[.0016,.0024,.0024,.0016],'M_lace','lace',k=6)
    def drape(c,off): # keep a cord on the shoe
        c=c.copy(); Pa=np.vstack([x_ for x_ in me.V]); Fa=tris(np.vstack(me.F)); Na=vnormals(Pa,Fa); 
        for _ in range(3): pt,nn,fc,_b,sd=nearest(c,Pa,Fa,Na,.03); k=(fc>=0)&(sd<off); c[k]+=(nn*(off-sd)[:,None])[k]
        c[1:-1]=.5*c[1:-1]+.25*c[2:]+.25*c[:-2]; return c
    for sd in(1,-1):
        lp=np.array([[0,0,0],[.010,.004,.004],[.024,.010,.001],[.034,.018,-.008],[.032,.026,-.012],[.020,.020,-.003],[.008,.008,.0035],[0,.0005,.0015]]); c=CubicSpline(np.linspace(0,1,8),lp)(np.linspace(0,1,26)); c=m+c[:,:1]*sd*x+c[:,1:2]*f+c[:,2:3]*up; tube(me,drape(c,.0016),.00125,'M_lace','lace',k=5)
        lp=np.array([[0,0,.001],[.008,.012,.002],[.016,.030,-.004],[.030,.040,-.012],[.040,.044,-.022]]); c=CubicSpline(np.linspace(0,1,5),lp)(np.linspace(0,1,20)); c=m+c[:,:1]*sd*x+c[:,1:2]*f+c[:,2:3]*up; tube(me,drape(c,.0016),np.r_[np.full(17,.00125),.0014,.0014,.0012],'M_lace','lace',k=5)
    # tongue: from under the laces up in front of the ankle
    th=np.linspace(-1,1,9); rowsT=np.linspace(0,1,9); base=S(np.array([N/2]),np.array([1.0]))[0]; b2=S(np.array([N/2]),np.array([.80]))[0]; d=unit(base-b2); Pg=np.zeros((9,9,3))
    for a,xa in enumerate(th):
        for c_,rr in enumerate(rowsT): Pg[a,c_]=b2+d*(rr*(np.linalg.norm(base-b2)+.020-.004*xa*xa*xa*xa))+np.array([xa*(.017+.004*rr),0,-.004*xa*xa])
    q=Pg.reshape(-1,3); 
    for _ in range(4):
        pt,n,f_,_b,sd=near(q,.05); q=q+n*np.where(f_>=0,.0042-sd,0)[:,None]; Pg=q.reshape(9,9,3); Pg[1:-1]=.5*Pg[1:-1]+.25*Pg[2:]+.25*Pg[:-2]; Pg[:,1:-1]=.5*Pg[:,1:-1]+.25*Pg[:,2:]+.25*Pg[:,:-2]; q=Pg.reshape(-1,3)
    _,n,_,_,_=near(q,.05); inn=(q-n*.0022).reshape(9,9,3); 
    me.grid(Pg,uvg(Pg),LE,'tongue'); me.grid(inn,uvg(inn),'M_lining','tongue',flip=True)
    rim=lambda A,B:np.stack([A,B],1); me.grid(rim(Pg[:,-1],inn[:,-1]),uvg(rim(Pg[:,-1],inn[:,-1])),LE,'tongue'); me.grid(rim(Pg[0],inn[0]),uvg(rim(Pg[0],inn[0])),LE,'tongue'); me.grid(rim(Pg[-1],inn[-1]),uvg(rim(Pg[-1],inn[-1])),LE,'tongue',flip=True)
    offT=.0025
else:
    th=np.arange(N+1)*1.0; tt=np.r_[0,.03,.07,.12,.18,.24,.30,.36,.42,.48,.54,.60,.67,.74,.81,.88,.94,1]; TH,TT=np.meshgrid(th,tt,indexing='ij'); off=.0010*np.ones_like(TT); P=S(TH,TT,off); me.grid(P[:-1],uvg(P[:-1],True),LE,'upper',closed=True)
    # apron: a raised, gathered seam in U form round the vamp
    a=np.linspace(-1,1,71); thA=N/2+a*N*.215; tA=.455+.02*np.cos(a*np.pi/2)+.50*np.abs(a)**3.2; k=tA<.97; cs=S(thA[k],tA[k],.0010+.0009*np.clip((.985-tA[k])/.08,0,1)); r=.0017*np.ones(k.sum()); r*=1+.12*np.cos(np.arange(k.sum())*np.pi); tube(me,cs,r,LE,'apron',k=6)
    s2=S(thA[k],tA[k]+.035,.0013); s3=S(thA[k],tA[k]+.043,.0013); q=np.stack([s2,s3],1); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s2,axis=0),axis=1))]; me.grid(q,np.stack([np.stack([s,0*s],1),np.stack([s,0*s+.0009],1)],1),'M_shoe_stitch','stitch')
    # strap over the instep
    a=np.linspace(-1,1,45); w=np.linspace(-1,1,9); A_,W_=np.meshgrid(a,w,indexing='ij'); f_c=.655*L; ctr=np.zeros((45,3))
    # strap line: walk over the surface where the length position is constant
    Gs=S(*np.meshgrid(np.linspace(N*.22,N*.78,260),np.linspace(0,1,120),indexing='ij')).reshape(-1,3); kd=cKDTree(Gs[:,:2]); hz=lambda x,y:Gs[kd.query(np.c_[x,y])[1]]
    prof=[]
    for wi in w:
        ang=np.linspace(-1.30,1.30,45); c0=np.array([0.,f_c+wi*.0125,.004]); an=np.arctan2(Gs[:,0],Gs[:,2]-c0[2]); row=[]
        for a0 in ang:
            d2=((an-a0)*.05)**2+(Gs[:,1]-c0[1])**2; k_=np.argsort(d2)[:14]; ww_=1/(d2[k_]+4e-6); R0=(np.hypot(Gs[k_,0],Gs[k_,2]-c0[2])*ww_).sum()/ww_.sum(); row.append([math.sin(a0)*R0,c0[1],c0[2]+math.cos(a0)*R0])
        prof.append(np.array(row))
    Ps=np.stack(prof,1); nn=unit(np.cross(np.gradient(Ps,axis=0),np.gradient(Ps,axis=1))); nn*=np.sign((nn[...,2]).mean()); hgt=np.array([.0002,.0024,.0032,.0033,.0033,.0033,.0032,.0024,.0002]); Ps=Ps+nn*(.0010+hgt)[None,:,None]; me.grid(Ps,uvg(Ps),LE,'strap',flip=False)
    offT=.0010
# topline: rolled edge and lining
ring=lambda off,dz:S(np.arange(N),np.ones(N),off)+np.array([0,0,1.])*dz; tp=S(np.arange(N),np.ones(N),0.); inn=unit(np.c_[cen-tp[:,:2],0*tp[:,:1]]); R_=[tp+NG[:,-1]*offT,tp+NG[:,-1]*offT*.7+Z*.0011,tp+Z*.0016-NG[:,-1]*.0006,tp-NG[:,-1]*.0022+Z*.0006,tp-NG[:,-1]*.0028-Z*.004,tp-NG[:,-1]*.0022-Z*.013,tp-NG[:,-1]*.0015-Z*.026]; Pg=np.stack(R_,1); 
qq=Pg[:,3:].reshape(-1,3); qq=out(qq,.0024,2); Pg[:,3:]=qq.reshape(N,-1,3)
me.grid(Pg[:,:4],uvg(Pg[:,:4],True),LE,'topline',closed=True); me.grid(Pg[:,3:],uvg(Pg[:,3:],True),'M_lining','lining',closed=True)
# welt, sole, heel
def ringz(o,z): return np.c_[E+ (outN*np.asarray(o)[...,None] if np.ndim(o) else outN*o),z]
tn=unit(np.roll(E,-1,0)-np.roll(E,1,0)); outN=np.stack([tn[:,1],-tn[:,0]],1); outN*=np.sign((outN*(E-np.array([0,.5*L]))).sum(1).mean()); 
for _ in range(6): outN=unit(.5*outN+.25*np.roll(outN,1,0)+.25*np.roll(outN,-1,0))
fz=feather(s_); ww=(.0048 if style=='derby' else .0026)*(.45+.55*smooth01(s_,.30,.5)); sp=.003*smooth01(s_,.86,1.08); bot=-SOLE+sp; mid_=smooth01(s_,.30,.36)*(1-smooth01(s_,.42,.60)); shank=np.where(s_<.45,smooth01(s_,.285,.30),1-smooth01(s_,.45,.66)); 
wt=.0036; o1=ww; 
W1=[ringz(-.004,fz+.0004),ringz(o1-.0010,fz+.0004),ringz(o1,fz-.0006),ringz(o1,fz-wt+.0004)]
me.grid(np.stack(W1,1),uvg(np.stack(W1,1),True),'M_welt','welt',closed=True,flip=True)
# welt stitches
if style=='derby':
    s=np.arange(N+1); A=ringz(o1*.45,fz+.0007); B=ringz(o1*.45+.0009,fz+.0007); q=np.stack([A,B],1); sl=np.r_[0,np.cumsum(np.linalg.norm(np.roll(A,-1,0)-A,axis=1))]; me.grid(q,np.stack([np.stack([sl,0*sl],1),np.stack([sl,0*sl+.0009],1)],1),'M_shoe_stitch','stitch',closed=True,flip=True)
solb=np.minimum(np.where(s_<.30,fz-wt-.0045,bot+shank*.0075),fz-wt-.0035); W2=[ringz(o1,fz-wt+.0004),ringz(o1-.0009,fz-wt),ringz(o1-.0009,fz-wt-.0004),ringz(o1-.0002,fz-wt-.0010),ringz(o1-.0002,solb+.0010),ringz(o1-.0014,solb)]
me.grid(np.stack(W2,1),uvg(np.stack(W2,1),True),'M_sole','sole',closed=True,flip=True)
def cap(R,mat,part,down=True): # close a ring with strips across: no fan
    h=N//2; a=R[0:h+1]; c=np.vstack([R[0:1],R[:h-1:-1]]) if N%2==0 else R; w=np.linspace(0,1,5); Pg=a[:,None]*(1-w)[None,:,None]+c[:,None]*w[None,:,None]; me.grid(Pg,Pg[...,:2],mat,part,flip=not down)
cap(W2[-1],'M_sole','sole',True)
hs=np.where(s_<.30)[0]; hs=np.r_[hs[hs>N//2],hs[hs<=N//2]]; hr=np.vstack([E[hs]+outN[hs]*(o1[hs]-.0002)[:,None]]); front=np.linspace(hr[-1],hr[0],10)[1:-1]; front[:,1]+=-.004*np.sin(np.linspace(0,np.pi,8)); loop=np.vstack([hr,front]); nl=len(loop); lc=loop.mean(0); top=np.interp(np.arange(nl),[0,nl],[0,0])
zt_=np.r_[solb[hs]+.0006,np.full(8,solb[hs].max()+.003)]; in_=lambda d:loop+unit(lc-loop)*d; H=[np.c_[in_(.0004),zt_],np.c_[in_(.0004),zt_-.0006],np.c_[in_(.0010),np.full(nl,-SOLE+.0050)],np.c_[in_(.0014),np.full(nl,-SOLE+.0046)],np.c_[in_(.0011),np.full(nl,-SOLE+.0042)],np.c_[in_(.0011),np.full(nl,-SOLE+.0008)],np.c_[in_(.0019),np.full(nl,-SOLE)]]
me.grid(np.stack(H,1),uvg(np.stack(H,1),True),'M_sole','heel',closed=True,flip=True)
R=H[-1]; c=np.array([lc[0],lc[1],-SOLE]); me.add(np.vstack([R,c]),[(i,(i+1)%nl,nl) for i in range(nl)][::1],np.vstack([R,c])[:,:2],'M_sole','heel')
# sock: from inside the shoe to above the trouser hem
sf=bodyF[((V[bodyF][:,:,0]>0)&(fv[bodyF][:,:,2]>.030)&(fv[bodyF][:,:,2]<.19)&(fv[bodyF][:,:,1]<cen[1]+.11)).all(1)]; su,si=np.unique(sf,return_inverse=True); si=si.reshape(-1,3); q=fv[su]-vnormals(fv,bodyF)[su]*.0017; zz=fv[su][:,2]; an=np.arctan2(q[:,0]-cen[0],q[:,1]-cen[1])
me.add(q,si,np.c_[an*.04,q[:,2]],'M_sock','sock')
m=me.done(); F=m['F']
# make every patch face outward: test by the shoe middle line
Vl=m['V']; 
left=wor(Vl); mir=Vl*np.array([-1,1,1]); O2=O*np.array([-1,1,1]); acR=ac*np.array([-1,1,1]); fwR=fw*np.array([-1,1,1]); right=O2+Vl[:,:1]*acR+Vl[:,1:2]*fwR+Vl[:,2:3]*Z
FR=F.copy(); q=F[:,3]>=0; FR[q]=F[q][:,::-1]; FR[~q]=np.c_[F[~q][:,2::-1],-np.ones((~q).sum(),int)]; UR=m['U'].copy(); UR[q]=m['U'][q][:,::-1]; UR[~q,:3]=m['U'][~q][:,2::-1]
FR=np.where(FR>=0,FR+len(Vl),-1); Vw=np.vstack([left,right]); part=np.r_[m['part'],m['part']]
Wg=np.zeros((len(Vw),len(b.bn)))
ballf=loc(b.j('ball_l')[None])[0][1]; fcoord=np.r_[Vl[:,1],Vl[:,1]]; wb=smooth01(fcoord,ballf-.018,ballf+.022)
for i,S_ in enumerate('lr'): k=slice(i*len(Vl),(i+1)*len(Vl)); Wg[k,b.ix['foot_'+S_]]=1-wb[k]; Wg[k,b.ix['ball_'+S_]]=wb[k]
sk=part=='sock'; Wg[sk]=cloth_weights(b,Vw[sk],0.,k=12)
d=dict(R=Vw,F=np.vstack([F,FR]),U=np.vstack([m['U'],UR]),M=np.r_[m['M'],m['M']],mats=m['mats'],W=top4(Wg),bones=np.array(b.bn),part=part,comp=np.r_[m['comp'],m['comp']+m['comp'].max()+1]); d=orient(d,b); np.savez_compressed(HERE+f'/work/{who.capitalize()}_Shoes.npz',**d)
pt,n,f_,_b,sd=nearest(Vw,b.V,b.F,rad=.02); print('Q shoe points inside the skin',(sd[np.isin(part,['upper','quarter','lining','sock','tongue'])]<0).sum(),'tris',len(tris(np.vstack([F,FR]))),'lowest z',Vw[:,2].min().round(4),'foot lowest',O[2].round(4))
