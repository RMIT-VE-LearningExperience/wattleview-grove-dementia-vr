"""trousers.py WHO : straight trousers, cut from a flat pattern, sewn and draped in the arms-down pose over body and shoes -> work/Who_Trousers.npz"""
import sys; from tailor import *
who=sys.argv[1]; Who=who.capitalize(); b=Body(who); k=b.j('head')[2]/1.697; quick='quick' in sys.argv
h=.0125
# measures on the rest body
P=b.V; arm=b.W[:,b.group(('arm','hand','index','middle','ring','pinky','thumb'))].sum(1)>.4
from scipy.spatial import ConvexHull
def ring(z,pick,t=.008): s=P[(abs(P[:,2]-z)<t)&~arm&pick]; H=ConvexHull(s[:,:2]); q=s[H.vertices][:,:2]; return np.linalg.norm(q-np.roll(q,1,0),axis=1).sum(),s
al=np.ones(len(P),bool); zw=1.005*k; zs=np.arange(.86*k,1.0*k,.01); hip=max(ring(z,al)[0] for z in zs); waist=ring(zw,al)[0]
s=P[(abs(P[:,0])<.012)&(P[:,2]<1.0*k)&(P[:,2]>.6*k)&(np.arange(len(P))<b.nb)]; zc=s[:,2].min(); th=ring(zc-.03,P[:,0]>.004)[0]; print('Q waist %.3f hip %.3f crotch z %.3f thigh %.3f'%(waist,hip,zc,th))
FL=b.V[:b.nb,2].min()-.025   # floor
ease=.075; HP=hip+ease; WP=waist+.035; drop=.012; hem=FL+(.030 if who=='david' else .030); il=(zc-drop)-hem; rise=zw-(zc-drop)
# ---- pattern of the left leg (x to the inside of the leg is +, y up from the hem)
fe=.038; be=.072; wf=HP/4-.008; wb=HP/4+.008; kn=.53*il; ht=.60*(rise)
kf,kb=.113,.126; hf,hb=.105,.116
if who=='enzo': kf,kb,hf,hb=.111,.124,.103,.114
tf=wf+fe; Cf=tf/2; # crease in the middle of the leg
side=lambda x0,xk,xh,w,wy,o:np.vstack([bez((xh,0),(xh-(0),kn*.4),(xk,kn*.7),(xk,kn),30)[:-1],bez((xk,kn),(xk-.004,kn+.12),(x0+.020,il-.12),(x0+.017,il),30)[:-1],bez((x0+.017,il),(x0+.006,il+ht*.55),(w-o,wy-.06),(w,wy),30)])   # 11 mm less at the thigh: the side seam runs straight from the hip to the hem
# front
sF=side(-Cf,-kf,-hf,-Cf+.012,il+rise,0); cf=Cf-fe; inF=np.vstack([bez((hf,0),(hf,kn*.4),(kf,kn*.7),(kf,kn),30)[:-1],bez((kf,kn),(kf+.004,kn+.15),(Cf-.016,il-.09),(Cf,il),30)]); crF=np.vstack([bez((Cf,il),(Cf-fe*.62,il+.002),(cf+.001,il+.022),(cf,il+ht*.62),24)[:-1],poly((cf,il+ht*.62),(cf-.006,il+rise-.006))])
wfr=WP/4; wfx=cf-.006-wfr; sF=side(-Cf,-kf,-hf,wfx,il+rise,0)
front=Panel('FL',[('hem',poly((-hf,0),(hf,0))),('in',inF),('cr',crF),('waist',curve([crF[-1],((crF[-1][0]+wfx)/2,il+rise-.002),(wfx,il+rise)])),('side',sF[::-1])])
# back: longer crotch, slanted centre line
tb=wb+be; Cb=tb/2-.004; cb=Cb-be; sl=.030; up=.022; inB=np.vstack([bez((hb,0),(hb,kn*.4),(kb,kn*.7),(kb,kn),30)[:-1],bez((kb,kn),(kb+.006,kn+.14),(Cb-.030,il-.10),(Cb,il-.010),30)]); crB=np.vstack([bez((Cb,il-.010),(Cb-be*.60,il-.008),(cb-.001,il+.020),(cb-.006,il+ht*.72),24)[:-1],poly((cb-.006,il+ht*.72),(cb-sl,il+rise+up))]); wbx=cb-sl-WP/4
sB=side(Cb-tb,-kb,-hb,wbx,il+rise,0); back=Panel('BL',[('hem',poly((-hb,0),(hb,0))),('in',inB),('cr',crB),('waist',curve([crB[-1],((crB[-1][0]+wbx)/2,il+rise+up*.40),(wbx,il+rise)])),('side',sB[::-1])])
mir=lambda p,n:Panel(n,[(e,(q*np.array([-1,1]))[::-1]) for e,q in p.e[::-1]]); FR,BR=mir(front,'FR'),mir(back,'BR')
front.flip=True; FR.flip=True
C=Cloth([front,back,FR,BR],[('FL','in','BL','in',0),('FL','side','BL','side',0),('FR','in','BR','in',0),('FR','side','BR','side',0),('FL','cr','FR','cr',1),('BL','cr','BR','cr',1)],h)
# ---- first shape: tubes round the legs, joined to a wide ring at the hip
def place(n,u):
    sg=1 if n[1]=='L' else -1; x,y=u[0]*sg,u[1]; z=hem+y; fr=n[0]=='F'; J=lambda q:b.j(q+'_l'); hp,kp,ap=J('thigh'),J('calf'),J('foot'); 
    a=np.interp(z,[ap[2],kp[2],hp[2]],[0,1,2]); c=ap+(kp-ap)*a if a<=1 else kp+(hp-kp)*(a-1); 
    Wl=np.interp(y,[0,kn,il],[hf+hb,kf+kb,(tf+tb)/2])*2; r=Wl/(2*math.pi); ctr=np.interp(y,[kn,il],[0,0]); half=np.interp(y,[0,kn,il],[hf,kf,tf/2] if fr else [hb,kb,tb/2]); f=np.clip(x/half,-1,1); an=f*math.pi/2   # -1 outside, +1 inside
    L=np.array([c[0]-r*math.sin(an)*1.0+(0), c[1]+(-1 if fr else 1)*r*math.cos(an)*1.12-.005,z])
    edge0=cf if fr else cb; w=(edge0-x)/(wf if fr else wb); an2=np.clip(w,-.25,1)*math.pi/2; T=np.array([(.198*k)*math.sin(an2),-.018+(-1 if fr else 1)*.158*math.cos(an2),z-(0 if fr else .0)])
    t=float(smooth01(y,il-.05,il+.055)); q=L*(1-t)+T*t; return q*np.array([sg,1,1])
C.init(place); C.physics(rho=.27,kw=3000,kf=2500,ks=90,B=8e-5,press=.25,seamB=3.)
# ---- collider: body and shoes, moved from the A-pose to the standing pose
sh=np.load(HERE+f'/work/{Who}_Shoes.npz'); Fsh=tris(sh['F']); isft=b.W[:,b.group(('foot','ball','toe'))].sum(1)>.5; keep=np.isin(sh['part'],['upper','quarter','topline','welt','lace','tongue','strap','sock']); Fsh=Fsh[keep[Fsh].all(1)]
nohand=~(b.W[:,b.group(('arm','hand','index','middle','ring','pinky','thumb'))].sum(1)>.3); low=(b.V[:,2]<1.12*k)&nohand&~isft; Fb=b.F[low[b.F].all(1)]; Vr=np.vstack([b.V,sh['R']]); Wr=np.vstack([b.W,sh['W']]); FF=np.vstack([Fb,Fsh+len(b.V)])
R0=95; T0=lambda f:float(smooth01(f,10,50)); cache={}; ns_=len(sh['R'])
rise_=lambda f:-.20*(1-float(smooth01(f,40,R0)))   # the foot comes into the trouser leg from below, as when a person puts it on: the hem lies over the shoe and the laces
def pose(f):
    t=(round(T0(f),4),round(rise_(f),5))
    if t not in cache: V=b.skin(Vr,Wr,t[0]); V[-ns_:,2]+=t[1]; cache[t]=(V,vnormals(V,FF))
    return cache[t]
def cols(f0): 
    def c(f): V0,_=pose(f+f0); V1,N=pose(f+f0+1); return V0,V1,N,FF
    return c
C.thick[:]=.0035
# waist: held on a level ring, 4 mm off the skin
wi=np.unique(np.concatenate([C.ids(p,'waist') for p in('FL','BL','FR','BR')]))
def ringpin():   # level on the resting body; then it turns with the pelvis
    V=b.posed(0.); pt,n,f,_,sd=nearest(C.x[wi],V,Fb,vnormals(V,Fb),.09); q=pt+n*.004; q[:,2]=zw; R_,T_=b.mats(1.); i=b.ix['pelvis']; q=q@R_[i].T+T_[i]; V=b.posed(1.)
    for _ in range(3): pt,n,f,_b,sd=nearest(q,V,Fb,vnormals(V,Fb),.05); q=np.where((f>=0)[:,None],q+n*(.004-sd)[:,None]*np.array([1,1,0]),q)
    return q
for i,q in zip(wi,ringpin()): C.pins[i]=(q,60.)
C.run(12,cols(0),g=0,damp=30,rself=0,nsub=30); 
for i,q in zip(wi,ringpin()): C.pins[i]=(q,200.)
C.run(R0,cols(12),damp=6,rself=.006,mu=.08,nsub=30)
C.run(40 if quick else 130,cols(R0+12),damp=lambda f:1.5 if f<80 else 6,rself=.006,mu=.15,nsub=30); cache.clear()
np.savez(HERE+f'/work/{who}_trousers_sim.npz',x=C.x); C.surf(smooth=2)
from scipy.spatial import cKDTree
ks_=np.isin(sh['part'],['tongue','lace']); Vs_=b.skin(sh['R'],sh['W'],1.); Es_=np.sort(np.vstack([C.F[:,[0,1]],C.F[:,[1,2]],C.F[:,[2,0]]]),1); Es_,cn_=np.unique(Es_,axis=0,return_counts=True); bd_=np.zeros(len(C.X),bool); bd_[Es_[cn_==1].ravel()]=True; bd_=bd_|np.isin(np.arange(len(bd_)),Es_[bd_[Es_].any(1)]); lo_=C.X[:,2]<.30; hem_=np.where(bd_&lo_)[0]; _,j_=cKDTree(C.X[hem_][:,:2]).query(Vs_[ks_][:,:2]); up_=Vs_[ks_][:,2]>C.X[hem_][j_,2]+.008
# the tongue is soft: what stands through the cloth above the hem goes back under it
Vk_=Vs_.copy(); assert who!='david' or ks_.any(); ik_=np.where(ks_)[0]
for it in range(4 if ks_.any() else 0):
    pt,n,f,bc_,sd=nearest(Vk_[ik_],C.X,C.F,C.N,.03); q=(f>=0)&(sd>-.0035)&(sd<.012)&up_; q[q]=~bd_[C.F[f[q]]].any(1); Vk_[ik_[q]]-=n[q]*(sd[q]+.0035)[:,None]
    if it in(0,3): print('Q shoe points through the trousers',int((q&(sd>0)).sum()),'worst mm',round(float(np.max(np.where(q,sd,-1)))*1000,1))
ch_=np.linalg.norm(Vk_-Vs_,axis=1)>1e-6; sd_=dict(sh); R_=b.unskin(Vk_,sh['W'],1.); sd_['R']=np.where(ch_[:,None],R_,sh['R']); np.savez_compressed(HERE+f'/work/{Who}_Shoes.npz',**sd_)
exec(open(HERE+'/trousers_finish.py').read())
