"""belt2.py : David's leather belt after reference photos (satin nickel frame open under the tail, prong in a real hole, leather keeper, burnished edges, sewn edge). One strap: heel bar -> round the waist -> under the front bar -> tail over the heel bar.
work/David_Trousers_nobelt.npz -> work/David_Trousers.npz. t = metres from the middle of the front to his left side."""
import sys; from tailor import *
who='david'; Who='David'; b=Body(who); b.level(); src=open(HERE+'/belt.py').read(); exec(src[src.index("d0=dict("):src.index("C_=out(")].split('\n',1)[0]); exec(src[src.index("V=b.skin("):src.index("C_=out(")])
C_=out(c,.0012); me=Mesh(); H=.0165; T=.0034; s_=np.arange(N+1)/N*L; unwrap=lambda A,t:np.stack([np.interp(t%L,s_,np.r_[A[:,j],A[:1,j]]) for j in range(3)],-1)
def at(t): t=np.asarray(t,float); return unwrap(C_,t),unit(unwrap(n,t)),unit(unwrap(up,t))
def pt(t,z,o): t,z,o=np.broadcast_arrays(*[np.asarray(q,float) for q in(t,z,o)]); P,nn,uu=at(t); return P+uu*z[...,None]+nn*o[...,None]
T0,T1=.0195,L+.1150; TB,TH=-.0190,.0230; HO=[-.0585,-.0335,-.0085,.0165,.0415]; KE=.0505   # strap start, tip; front bar, heel bar; holes; keeper
off=PchipInterpolator([-9,L-.030,L-.017,L-.008,L+.008,L+.023,L+.036,L+.048,9],[0,0,.0002,.0010,.0034,.0052,.0044,.0037,.0036])   # inner face of the strap above the waistband
# outline of the strap: straight sides, a soft point at the tip
def hh(t): x=np.clip((np.asarray(t)-(T1-.026))/.026,0,1); return H-(H-.0088)*x**1.6
def outline():
    a=np.linspace(T0,T1-.0265,420); q=np.linspace(T1-.026,T1-.0032,14); top=[(t,hh(t)) for t in np.r_[a,q]]; e=hh(T1-.0032); arc=[(T1-.0032+.0032*math.sin(u),e-.0032+.0032*math.cos(u)-.0004*math.sin(u)) for u in np.linspace(.2,math.pi/2,6)]; h=top+arc; return np.array(h+[(t,-z) for t,z in h[::-1]])
OL=outline(); OLf=resample(OL,9000); kdO=cKDTree(OLf)
def pad(d): return -.0012*(1-smooth01(d,0,.0011))-.00042*np.exp(-((d-.0031)/.00075)**2)+.00045*smooth01(d,.0036,.0095)   # bevel, sewn groove, soft filled middle
LE,ED,TH_='M_belt','M_belt_edge','M_belt_stitch'
def face(t,z,k=0.): d=kdO.query(np.stack(np.broadcast_arrays(t,z),-1).reshape(-1,2))[0].reshape(np.broadcast(t,z).shape); return pt(t,z,off(t)+T+pad(d)-k)
uvf=lambda t,z:np.stack([t,z+.02],-1)
# face with square windows for the holes
dz=np.array([0,.0004,.0009,.0016,.0024,.0031,.0038,.0048,.0066,.0095]); hw=.0034
base=np.r_[np.arange(T0,L-.07,.0085),np.arange(L-.07,T1-.026,.0026),T1-.026+np.array([0,.004,.008,.012,.0155,.0185,.0205,.0222,.0236,.0246,.0253,.0257,.026])]; ht=[L+h for h in HO]
base=base[np.all([abs(base-h)>hw+.0008 for h in ht],0)]; tg=np.unique(np.r_[base,[h+s*hw for h in ht for s in(-1,0,1)]])
hfull=lambda t:np.interp(t,OL[:len(OL)//2,0],OL[:len(OL)//2,1]); 
zr=lambda h:np.r_[-h+dz*(h/H),-hw,0,hw,(h-dz*(h/H))[::-1]]
Z=np.stack([zr(hfull(t)) for t in tg]); TT=np.broadcast_to(tg[:,None],Z.shape); P=face(TT,Z); U=uvf(TT,Z); jz=len(dz); a,c2=P.shape[:2]; I,J=np.meshgrid(np.arange(a-1),np.arange(c2-1),indexing='ij'); keep=np.ones(I.shape,bool)
for h in ht: i=np.argmin(abs(tg-h)); keep[i-1:i+1,jz:jz+2]=False
id_=lambda x,y:x*c2+y; F=np.stack([id_(I,J),id_(I+1,J),id_(I+1,J+1),id_(I,J+1)],-1)[keep]; me.add(P.reshape(-1,3),F,U.reshape(-1,2),LE,'belt')
# holes: patch from the square to the oval, rolled rim, wall and dark bottom
K=32; an=np.linspace(0,2*math.pi,K+1)
for h in ht:
    used=abs(h-L-HO[2])<1e-6; rt,rz=(.0036,.0023) if used else (.0019,.0016); ct=h+(.0009 if used else 0); ca,sa=np.cos(an),np.sin(an); m=np.maximum(abs(ca),abs(sa)); sq=np.stack([h+hw*ca/m,hw*sa/m],1); ov=lambda k:np.stack([ct+rt*k*ca,rz*k*sa],1)
    R=[(sq,0),(.5*sq+.5*ov(1.3),.00002),(ov(1.22),.00006),(ov(1.08),.00016),(ov(1.0),.0004)]; me.grid(np.stack([face(q[:,0],q[:,1],k) for q,k in R],1),np.stack([uvf(q[:,0],q[:,1]) for q,_ in R],1),LE,'belt')
    W_=[(1.,.0004),(.97,.0010),(.95,.0026)]; me.grid(np.stack([face(*ov(k).T,dd) for k,dd in W_],1),np.zeros((K+1,3,2)),ED,'belt'); q=ov(.96); me.grid(np.stack([face(q[:,0]*0+ct,q[:,1]*0,.0025),face(q[:,0],q[:,1],.0025)],1),np.zeros((K+1,2,2)),'M_sole','belt')
# dark edge along the outline, closed at the heel by a rounded end
tn=unit(np.gradient(OL,axis=0)); nrm=np.stack([-tn[:,1],tn[:,0]],1); nrm*=np.where((nrm*np.array([0,1])*np.sign(OL[:,1:])).sum(1,keepdims=True)<-1e-6,-1,1); nrm[OL[:,0]>T1-.0005]=[1,0]
sec=[(0,T-.0012),(.00028,T-.0017),(.0004,T*.5),(.00028,.0006),(0,.0001)]; G=np.stack([pt(OL[:,0]+nrm[:,0]*x,OL[:,1]+nrm[:,1]*x,off(OL[:,0])+y) for x,y in sec],1); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(OL,axis=0),axis=1))]; me.grid(G,np.stack(np.broadcast_arrays(sl[:,None],np.arange(5)[None]*.0008),-1),ED,'belt')
zz=np.linspace(-H,H,9); an2=np.linspace(-90,90,7)*math.pi/180; me.grid(np.stack([pt(T0-.0021*np.cos(a_),zz,T/2-.0001+(T/2-.0003)*np.sin(a_)) for a_ in an2],1),np.stack([uvf(T0+0*zz+a_*.002,zz) for a_ in an2],1),LE,'belt')
# inner face, seen from below or above beside the buckle
ti=np.r_[np.arange(T0,L-.05,.012),np.arange(L-.05,T1-.027,.005),T1-.026,T1-.016,T1-.008,T1-.003]; zi=np.array([-1,0,1.]); me.grid(pt(ti[:,None],zi[None]*hfull(ti)[:,None],off(ti)[:,None]+.0001),np.zeros((len(ti),3,2)),ED,'belt')
# sewn line: each stitch is a small rounded thread in the groove, 3.1 mm from the edge, 3.6 mm long
i_o=resample(np.array([q for q in OL-nrm*.0031 if q[0]<T1-.0030]),6000); sd=np.r_[0,np.cumsum(np.linalg.norm(np.diff(i_o,axis=0),axis=1))]; ns=int(sd[-1]/.0036); SV=[]; SF=[]; SU=[]
def stitches(fn,ns,part,ln=.00285,wd=.00034,hi=.00036,pick=None,low=False):
    q0=np.arange(ns)*.0036+.0018; q0=q0 if pick is None else q0[pick(q0)]; ns=len(q0); x=np.array([-.5,-.32,0,.32,.5])*ln; ht_=np.array([-.25,.75,1,.75,-.25])*hi; wv=np.array([.35,.95,1,.95,.35])*wd; ys=np.array([-1,-.55,.55,1]); hy=np.array([-.6,.75,.75,-.6]); V=[]
    if low: x,ht_,wv,ys,hy=x[[0,2,4]],ht_[[0,2,4]],wv[[0,2,4]]*1.1,ys[[0,1,3]]*np.array([1,0,1]),hy[[0,1,3]]
    for x_,h_,w_ in zip(x,ht_,wv): V.append(np.stack([fn(q0+x_,y_*w_,h_*(1 if hy_>0 else 0)+(hy_-.75)*.00022) for y_,hy_ in zip(ys,hy)],1))
    V=np.stack(V,1); a1,b1=len(x),len(ys); f=np.array([(i*b1+j,(i+1)*b1+j,(i+1)*b1+j+1,i*b1+j+1) for i in range(a1-1) for j in range(b1-1)]); me.add(V.reshape(-1,3),(f[None]+np.arange(ns)[:,None,None]*a1*b1).reshape(-1,4),np.zeros((ns*a1*b1,2)),TH_,part)
def alongface(s,w,h):
    q=np.stack([np.interp(s,sd,i_o[:,j]) for j in(0,1)],1); q2=np.stack([np.interp(s+1e-4,sd,i_o[:,j]) for j in(0,1)],1); d_=unit(q2-q); q=q+np.stack([-d_[:,1],d_[:,0]],1)*w; return face(q[:,0],q[:,1],-h)
fr_t=lambda s:np.interp(s,sd,i_o[:,0]); near_=lambda s:(fr_t(s)>L-.075); stitches(alongface,ns,'belt_stitch',pick=near_); stitches(alongface,ns,'belt_stitch',pick=lambda s:~near_(s)&(fr_t(s)>.068),low=True)
# leather keeper round both layers, with its own padded face, dark edges and two sewn lines
o1=float(off(L+KE))+T+.0007; hk=H+.0009; prof=[(-hk+.004,-.0010),(-hk-.0002,-.0009),(-hk-.0012,.0004),(-hk-.0013,o1*.5),(-hk-.0011,o1-.0012),(-hk-.0002,o1-.0001)]; prof=np.array(prof+[(z,o1+.0003*(1-(z/hk)**2)) for z in np.linspace(-hk+.0015,hk-.0015,9)]+[(-z,o) for z,o in prof[::-1]]); 
pf=np.stack([PchipInterpolator(np.arange(len(prof)),prof[:,j])(np.linspace(0,len(prof)-1,64)) for j in(0,1)],1); pn=unit(np.gradient(pf,axis=0)); pn=np.stack([-pn[:,1],pn[:,0]],1); pn*=np.sign((pn*(pf-[0,o1*.45])).sum(1).mean()); pl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pf,axis=0),axis=1))]
kw=.0046; wx_=np.array([-1,-.93,-.80,-.66,-.5,0,.5,.66,.80,.93,1])*kw; th=np.array([.0007,.0012,.00142,.00132,.0017,.0019,.0017,.00132,.00142,.0012,.0007])
kp=lambda i,w,h:pt(L+KE+w,np.interp(i,np.arange(64),pf[:,0])+np.interp(i,np.arange(64),pn[:,0])*h,np.interp(i,np.arange(64),pf[:,1])+np.interp(i,np.arange(64),pn[:,1])*h)
gi=np.arange(64.); me.grid(np.stack([kp(gi,w,h) for w,h in zip(wx_,th)],1),np.stack([np.stack([pl+.1,.02+w*1.9+0*pl],-1) for w in wx_],1),LE,'keeper')
for sg in(-1,1): me.grid(np.stack([kp(gi,sg*kw,.0007),kp(gi,sg*(kw+.00015),.0003),kp(gi,sg*kw,0*gi)],1),np.zeros((64,3,2)),ED,'keeper')
for sg in(-1,1): stitches(lambda s,w,h,sg=sg:kp(np.interp(s+.003,pl,gi),sg*.66*kw+w,.00132+h),int((pl[-1]-.006)/.0036),'keeper',ln=.0026,wd=.00028,hi=.00032)
# frame: one ring, section from the inner to the outer outline; the arms go down beside the strap to the heel bar
def rr(t0,t1,h,r0,r1,m=7,ns=10):
    q=[]; side=lambda a,b,k:[tuple(np.array(a)+(np.array(b)-np.array(a))*i/k) for i in range(k)]
    cs=[((t0+r0,h-r0),r0,90),((t0+r0,-h+r0),r0,180),((t1-r1,-h+r1),r1,270),((t1-r1,h-r1),r1,0)]; arcs=[[(cx+r*math.cos(math.radians(a0+90*i/(m-1))),cy+r*math.sin(math.radians(a0+90*i/(m-1)))) for i in range(m)] for (cx,cy),r,a0 in cs]
    for i in range(4): q+=arcs[i][:-1]+side(arcs[i][-1],arcs[(i+1)%4][0],ns)
    return np.array(q)
hi_=H+.0010; oA=rr(TB-.0028,TH+.0016,hi_+.0037,.0030,.0016); iA=rr(TB+.0022,TH-.0014,hi_,.0008,.0006); mid=(oA+iA)/2; nf=lambda t:np.interp(t,[TB-.003,TB+.002,TB+.012,TH-.008,TH+.002],[T+.00185,T+.0018,.0044,.0026,.0023]); nf_=PchipInterpolator([-.03,TB,TB+.010,TH-.008,TH+.004],[T+.0019,T+.0018,.0045,.0027,.0023])
sc=[(.04,-.9),(0,-.55),(0,.35),(.035,.68),(.11,.90),(.22,.985),(.5,1.03),(.78,.985),(.89,.90),(.965,.68),(1,.35),(1,-.55),(.96,-.9),(.5,-.95),(.04,-.9)]; th_=np.interp(mid[:,0],[TB+.002,TB+.012,TH],[.00180,.00165,.00130])
G=np.stack([pt(*(iA+(oA-iA)*s).T,nf_(mid[:,0])+h*th_) for s,h in sc],1); kc=len(mid); lf=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([mid,mid[:1]]),axis=0),axis=1))]; me.grid(G,np.stack(np.broadcast_arrays(lf[:,None],np.linspace(0,.010,len(sc))[None]),-1),'M_buckle','buckle',closed=True)
# prong: from the heel bar under the tail, up through the hole, over the front bar in its notch
pt_=np.array([[TH,.0030],[.010,.0024],[-.002,.0030],[-.0066,.0036],[-.0089,.0056],[-.0118,.0067],[TB+.0030,.0068],[TB+.0004,.0069],[TB-.0020,.0066],[TB-.0033,.0056],[TB-.0035,.0050]]); up_=np.linspace(0,len(pt_)-1,44); q=np.stack([PchipInterpolator(np.arange(len(pt_)),pt_[:,j])(up_) for j in(0,1)],1); r=np.interp(up_,[0,6,8,9,10],[.00150,.00142,.00136,.0011,.0004]); a_=np.linspace(0,2*math.pi,17); d_=unit(np.gradient(q,axis=0)); G=np.stack([pt(q[:,0]-d_[:,1]*math.sin(u)*r*.72,np.cos(u)*r*1.12,q[:,1]+d_[:,0]*math.sin(u)*r*.72) for u in a_],1); me.grid(G,np.stack(np.broadcast_arrays(up_[:,None]*.004,a_[None]*.0014),-1),'M_buckle','buckle')
me.grid(np.stack([np.repeat(G[-1:].mean(1),17,0),G[-1]],1),np.zeros((17,2,2)),'M_buckle','buckle')
# loops of the trouser cloth over the belt
for t0 in(.0845,-.085,.230,-.230,L/2-.045,L/2+.045):
    tail=0<t0<.12; o2=T+.0012+(.0036 if tail else 0); wv=np.array([-.0052,-.0049,-.0036,-.003,0,.003,.0036,.0049,.0052]); zs=np.array([(-H-.0050,-.0045),(-H-.0046,-.0008),(-H-.0036,o2*.40),(-H-.0016,o2*.84),(-H+.0010,o2+.0002),(-H*.5,o2+.0005),(0,o2+.0006),(H*.5,o2+.0005),(H-.0010,o2+.0002),(H+.0012,o2*.82),(H+.0024,o2*.40),(H+.0028,-.0030)]); hz=np.array([-.0011,.00005,.0003,.00005,.00025,.00005,.0003,.00005,-.0011]); wz=np.r_[.90,.96,np.ones(len(zs)-4),.97,.92][:,None]; me.grid(pt(t0+wv[None]*wz,zs[:,:1],zs[:,1:]+hz[None]),np.stack(np.broadcast_arrays(wv[None],zs[:,:1]),-1),'M_trousers','loop')
# weights: the zone of the buckle is one stiff piece
d=me.done(); W0=d0['W'][wb]; kd=cKDTree(V.reshape(-1,3)); dd,j=kd.query(d['V'],6); w=1/(dd+.003)**2; w/=w.sum(1,keepdims=True); W=(W0[j]*w[...,None]).sum(1); cs=np.linalg.norm(d['V'][:,:2]-at(.002)[0][:2],axis=1)*np.where(d['V'][:,1]<0,1,9); m_=np.isin(d['part'],['buckle']); r4=W[m_].mean(0); k_=1-smooth01(cs,.034,.085); k_[m_]=1; k_[d['part']=='loop']*=.0; W=top4(W*(1-k_)[:,None]+r4*k_[:,None]); d['R']=b.unskin(d['V'],W,1.); d['W']=W; d['bones']=d0['bones']; d=orient(d,b); del d['V']
exec(src[src.index("# the trouser cloth stays under"):])
