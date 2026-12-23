"""belt.py [david]: leather belt with a frame buckle, loops and tail, laid on the waistband of the finished trousers; it is added to work/Who_Trousers.npz (the clean copy is Who_Trousers_nobelt.npz)"""
import sys; from tailor import *
who=sys.argv[1] if len(sys.argv)>1 else 'david'; Who=who.capitalize(); b=Body(who); b.level(); d0=dict(np.load(HERE+f'/work/{Who}_Trousers_nobelt.npz')); wb=np.where(d0['part']=='waistband')[0]
V=b.skin(d0['R'],d0['W'],1.)[wb].reshape(-1,8,3); B0,B1=V[:,2],V[:,3]   # outer face of the waistband, low and high edge
if B0[0,0]>B0[2,0]: B0,B1=B0[::-1],B1[::-1]
N=240
def ringp(P): # closed ring, even steps, from the middle of the front to his left side
    i=np.argmin(np.where(P[:,1]<0,abs(P[:,0]),9)); P=np.roll(P,-i,0); P=np.vstack([P,P[:1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.arange(N)/N*s[-1]; return np.stack([np.interp(t,s,P[:,j]) for j in range(3)],1),s[-1]
lo,L=ringp(B0); hi,_=ringp(B1); 
nr=lambda P:unit(np.cross(np.roll(P,-1,0)-np.roll(P,1,0),[0,0,1.])*np.array([1,1,0]))
c=.5*(lo+hi); n=nr(c); n*=np.sign((n*(c-c.mean(0))).sum(1).mean())
up=unit(hi-lo)
def out(P,o): # smooth ring that stays o outside the waistband: a belt is stiff and goes straight over small hollows
    Q=P+n*o
    for _ in range(60):
        Q=.5*Q+.25*np.roll(Q,1,0)+.25*np.roll(Q,-1,0); g=((Q-P)*n).sum(1); Q=Q+n*np.maximum(o-g,0)[:,None]
    return Q
C_=out(c,.0012); me=Mesh(); H=.0165; T=.0030; s_=np.arange(N+1)/N*L; LE='M_leather' if who=='david' else 'M_leather_dark'
prof=[(-H+.0006,0),(-H,.0007),(-H,T-.0009),(-H+.0009,T),(-H*.45,T+.0003),(H*.45,T+.0003),(H-.0009,T),(H,T-.0009),(H,.0007),(H-.0006,0)]
def strap(P,nn,uu,U0,closed,o=0.,scale=None,part='belt',mat=LE):
    sc=np.ones(len(P)) if scale is None else scale; G=np.stack([P+uu*(z*sc)[:,None]+nn*(y+o)[:,None] if np.ndim(o) else P+uu*(z*sc)[:,None]+nn*(y+o) for z,y in prof],1); pl=np.r_[0,np.cumsum([math.hypot(prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]) for i in range(len(prof)-1)])]; me.grid(G,np.stack(np.broadcast_arrays(U0[:,None],pl[None]),-1),mat,part,closed=closed)
strap(C_,n,up,s_,True)
at=lambda t:(np.stack([np.interp(np.atleast_1d(t)%L,s_,np.r_[C_[:,j],C_[:1,j]]) for j in range(3)],1),unit(np.stack([np.interp(np.atleast_1d(t)%L,s_,np.r_[n[:,j],n[:1,j]]) for j in range(3)],1)),unit(np.stack([np.interp(np.atleast_1d(t)%L,s_,np.r_[up[:,j],up[:1,j]]) for j in range(3)],1)))
# tail: goes through the buckle and lies on the belt to his left, 16 cm, with a round tip
t=np.r_[np.linspace(-.012,.135,26),.143,.149,.153,.1555,.1565]; P,nn,uu=at(t); x=np.clip((t-.135)/.0215,0,1); sc=np.sqrt(np.clip(1-x**2,.0,1)); sc[-1]=.12; o=np.interp(t,[-.012,.004,.020,.030,.1565],[.0010,.0034,.0036,.0033,.0033]); strap(P,nn,uu,t,False,o=o,scale=sc)
# stitches along both edges of the belt
def line(t,z,o,w=.0009): P,nn,uu=at(t); me.grid(np.stack([P+uu*(z-w/2)+nn*o,P+uu*(z+w/2)+nn*o],1),np.stack([np.stack([t,0*t],1),np.stack([t,0*t+w],1)],1),'M_shoe_stitch','belt_stitch',flip=True)
for z in(-H+.0032,H-.0032): line(np.linspace(.156,L-.0185,152),z,T+.0008); line(np.linspace(.0225,.1352,24),z,.0033+T+.0008)
a_=np.linspace(-90,90,21)*math.pi/180; ca_,sa_=np.cos(a_),np.sin(a_); t_=.135+.0178*ca_; P_,nn_,uu_=at(t_); tt_=np.cross(uu_,nn_); tt_*=np.sign((tt_*(at(t_+.001)[0]-P_)).sum(1))[:,None]; q_=lambda d:P_+uu_*((H-.0032+d)*sa_)[:,None]+tt_*(d*ca_)[:,None]+nn_*(.0033+T+.0008); me.grid(np.stack([q_(-.00045),q_(.00045)],1),np.stack([np.stack([a_*.015,0*a_],1),np.stack([a_*.015,0*a_+.0009],1)],1),'M_shoe_stitch','belt_stitch',flip=True)   # round the tip
for h_ in(.052,.077,.102): # holes
    P,nn,uu=at(h_); a=np.arange(11)/10*2*math.pi; tt=np.cross(uu,nn); r=.0019; q=P+np.cos(a)[:,None]*r*tt+np.sin(a)[:,None]*r*uu+nn*(.0033+T+.00085); m_=P+nn*(.0033+T+.00085); me.grid(np.stack([np.repeat(m_,11,0),q],1),np.zeros((11,2,2)),'M_sole','hole')
# frame buckle: flat rounded rectangle; the tail passes over the bar on his right and under the frame on his left
P,nn,uu=at(.004); P,nn,uu=P[0],nn[0],uu[0]; tt=unit(np.cross(uu,nn)); tt*=np.sign(tt[0]); a_,b_,r=.0185,.0225,.006; q=[]
for cx,cy,g in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
    for a in np.linspace(0,90,6): a=math.radians(g+a); q.append((cx*(a_-r)+r*math.cos(a),cy*(b_-r)+r*math.sin(a)))
q=np.array(q); K=len(q); cen=P+nn*.0052; curve_=lambda x:-x*x*4.+.0026*np.clip((x*np.sign(tt[0])+.004)/.02,0,1)   # the frame follows the belly a little
fr=np.stack([cen+tt*x+uu*y+nn*curve_(x) for x,y in q]); rad=unit(np.stack([tt*x+uu*y for x,y in q])); pr=[(-.0024,-.0009),(-.0021,.0010),(-.0009,.0019),(.0009,.0019),(.0021,.0010),(.0024,-.0009),(0,-.0014),(-.0024,-.0009)]; G=np.stack([fr+rad*x+nn*z for x,z in pr],1); me.grid(G,np.zeros((K+1,len(pr),2)),'M_badge_clip','buckle',closed=True)
pg=np.array([cen+tt*x+nn*z for x,z in((-.0190,.0008),(-.0150,.0030),(-.006,.0036),(.006,.0040),(.0150,.0047),(.0192,.0046),(.0212,.0034))]); tube(me,pg,.0014,'M_badge_clip','buckle',k=7)
# loops of the trouser cloth over the belt
for t0 in(.085,-.085,.230,-.230,L/2-.045,L/2+.045):
    tail=0<t0<.15; o1=T+.0009+(.0033 if tail else 0); wv=np.array([-.005,-.0046,0,.0046,.005]); zs=[(-H-.0062,-.0004),(-H-.0040,.0006),(-H-.0022,o1*.65),(-H+.0010,o1+.0004),(0,o1+.0006),(H-.0010,o1+.0004),(H+.0012,o1*.65),(H+.0016,.0010)]; P,nn,uu=at(t0+wv); hz=np.array([-.0008,0,.0003,0,-.0008]); G=np.stack([P+uu*z+nn*(y+hz)[:,None] for z,y in zs],1); me.grid(G,np.stack(np.broadcast_arrays(wv[:,None],np.array([z for z,_ in zs])[None]),-1),'M_trousers' if who=='david' else 'M_trousers_dark','loop')
d=me.done(); W0=d0['W'][wb]; kd=cKDTree(V.reshape(-1,3)); dd,j=kd.query(d['V'],6); w=1/(dd+.003)**2; w/=w.sum(1,keepdims=True); W=(W0[j]*w[...,None]).sum(1); m_=np.isin(d['part'],['buckle']); W[m_]=W[m_].mean(0); W=top4(W); d['R']=b.unskin(d['V'],W,1.); d['W']=W; d['bones']=d0['bones']; d=orient(d,b); del d['V']
# the trouser cloth stays under the belt: at the hip it stood out over the belt edge
VT=b.skin(d0['R'],d0['W'],1.); pt=d0['part'].astype(str); lz=C_[:,2]-H; cc_=C_[:,:2].mean(0); ab=np.arctan2(C_[:,1]-cc_[1],C_[:,0]-cc_[0]); oi=np.argsort(ab); q_=VT[:,:2]-cc_; a_t=np.arctan2(q_[:,1],q_[:,0]); fz=np.interp(a_t,ab[oi],lz[oi],period=2*math.pi); fr_=np.interp(a_t,ab[oi],np.linalg.norm(C_[oi,:2]-cc_,axis=1),period=2*math.pi); dz=fz-VT[:,2]; lim=fr_-.0015+.42*np.clip(dz-.002,0,None); r_t=np.linalg.norm(q_,axis=1); m_=(pt!='waistband')&(dz<.07)&(r_t>lim); k_=lim[m_]/r_t[m_]; k_=1-(1-k_)*np.clip((.07-dz[m_])/.02,0,1); VT[m_,:2]=cc_+q_[m_]*k_[:,None]; print('Q trouser points put back under the belt',int(m_.sum()),'max mm %.1f'%(((1-k_)*r_t[m_]).max()*1000 if m_.any() else 0)); R_=b.unskin(VT,d0['W'],1.); d0['R'][m_]=R_[m_]
off=len(d0['R']); mats=[str(m) for m in d0['mats']]; mp=[]
for m in d['mats']:
    if str(m) not in mats: mats.append(str(m))
    mp.append(mats.index(str(m)))
o=dict(d0); o['R']=np.vstack([d0['R'],d['R']]); o['W']=np.vstack([d0['W'],d['W']]); o['F']=np.vstack([d0['F'],np.where(d['F']>=0,d['F']+off,-1)]); o['U']=np.vstack([d0['U'],d['U']]); o['M']=np.r_[d0['M'],np.array(mp)[d['M']]]; o['mats']=np.array(mats); o['part']=np.r_[d0['part'].astype('<U12'),d['part'].astype('<U12')]; o['comp']=np.r_[d0['comp'],d['comp']+d0['comp'].max()+1]
np.savez_compressed(HERE+f'/work/{Who}_Trousers.npz',**o); print('Q belt length %.3f'%L,'tris',len(tris(d['F'])),mats)
