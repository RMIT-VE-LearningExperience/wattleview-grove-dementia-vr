"""grip.py (plain Python): the object leads. A hand of the real skin (body mesh, weights) is put on a flat board: thumb on the upper side, four fingers under it, straight wrist.
Hand(k): skin of one hand, small forward kinematics of the fingers. solve(): place of the wrist, turn of the hand and finger bends so that the pads TOUCH the board and nothing goes into it.
Board space: u = to the person's left, v = up the page (away from the person), n = out of the page; origin = middle of the board (half thickness 0.175 cm)."""
import json,numpy as np,sys,os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,HERE); from act import *
from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as RR
FN=('index','middle','ring','pinky'); HALF=(11.5,15.75); LOW=-.175; TOP=.30; PAPER=10.4; TOPB=.175   # the paper lies on the board: top at .30
class Hand:
    def __init__(s,k,w=HERE+'../Saved/star15/w_body.json',near=2):
        W=json.load(open(w)); nm=[b[1] for b in W['B']]; R=np.array([b[2] for b in W['B']]); S=json.load(open(HERE+'data/David_R2_skel.json')); par=dict(zip(S['N'],S['par'])); s.k=k; s.sg=-1 if k=='l' else 1
        sub=['hand_'+k]
        for n in S['N']:
            if par[n] in sub and n not in sub: sub.append(n)
        s.B=sub; s.ix={n:i for i,n in enumerate(sub)}; s.par=[s.ix.get(par[n],-1) for n in sub]; g=np.array([R[nm.index(n)] for n in sub]); s.RP,s.RQ=g[:,:3],qn(g[:,3:]); h=0
        s.off=np.array([qr(qi(s.RQ[p]),s.RP[i]-s.RP[p]) if p>=0 else np.zeros(3) for i,p in enumerate(s.par)]); s.loc=np.array([qm(qi(s.RQ[p]),s.RQ[i]) if p>=0 else np.array([0,0,0,1.]) for i,p in enumerate(s.par)])
        V=np.array(W['V']); ids=[];w_=[]; wi={nm.index(n):i for i,n in enumerate(sub)}
        for v,l in enumerate(W['W']):
            t=sum(x for b,x in l if b in wi)
            if t>.98: ids.append(v); w_.append([(wi[b],x/t) for b,x in l if b in wi])
        s.ids=np.array(ids); s.V=V[ids]; s.M=np.zeros((len(ids),len(sub)))
        for i,l in enumerate(w_):
            for b,x in l: s.M[i,b]+=x
        s.use=np.nonzero(s.M.sum(0)>0)[0]
        # hand axes in the bone space of the hand
        q=qi(s.RQ[0]); P=lambda n:s.RP[s.ix[n+'_'+k]]; f=unit(P('middle_01')-s.RP[0]); sd=P('index_01')-P('pinky_01'); sd=unit(sd-f*(sd@f)); pn=np.cross(f,sd)*s.sg; s.f,s.sd,s.pn=(qr(q,x) for x in(f,sd,pn))   # fingers, thumb side, PALM side(+/-: checked below)
        th=qr(q,P('thumb_03')-s.RP[0]); c=qr(q,P('middle_03')-P('middle_01')); s.palm=s.pn if (c@s.pn)>0 else -s.pn; s.ax=unit(np.cross(s.f,s.palm))   # turn about ax by +deg = bend to the palm
        # dominant finger part of each skin point
        dom=s.M.argmax(1); s.part=np.array(['%s'%s._fing(sub[d]) for d in dom]); s.seg=np.array([s._seg(sub[d]) for d in dom])
        # mesh lines of the hand: a line that crosses the board plane shows the skin that goes through the board
        mp=-np.ones(len(V),int); mp[s.ids]=np.arange(len(s.ids)); T_=mp[np.array(W['T'])]; T_=T_[(T_>=0).all(1)]; s.T=T_; e=np.sort(np.concatenate([T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]),1); s.E=np.unique(e,axis=0)
        # pads: palm-side skin of the last phalanx
        s.pad={}
        from poke import normals
        T=np.array(W['T']); N=normals(V,T); N=-N if (N*(V-V.mean(0)))[:].sum()<0 else N; s.N0=N[ids]
        for fi in FN+('thumb',):
            i=s.ix[fi+'_03_'+k]; tipdir=unit(s.RP[i]-s.RP[s.ix[fi+'_02_'+k]]); m=np.nonzero((s.part==fi)&(s.seg==3))[0]; pd=s.palmdir(fi); a=(s.V[m]-s.RP[i])@tipdir; L=a.max(); m=m[(a>.25*L)&(a<.9*L)&(s.N0[m]@pd>.55)]; s.pad[fi]=m
    def palmdir(s,fi):
        """direction of the pad in the rest pose: right angle to the last phalanx, in the plane of the bend"""
        k=s.k; P=lambda j:s.RP[s.ix['%s_0%d_%s'%(fi,j,k)]]; a,b=P(2)-P(1),P(3)-P(2); t=unit(b); hq=s.RQ[0]
        if fi!='thumb': pd=qr(hq,s.palm); return unit(pd-t*(pd@t))
        # thumb: the pad looks to the index finger root side
        c=s.RP[s.ix['index_01_'+k]]*.5+s.RP[s.ix['middle_02_'+k]]*.5-P(3); return unit(c-t*(c@t))
    @staticmethod
    def _fing(n): return next((f for f in FN+('thumb',) if n.startswith(f) and 'metacarpal' not in n and '_palm' not in n),'palm')
    @staticmethod
    def _seg(n):
        for j in(3,2,1):
            if '_0%d'%j in n: return j
        return 0
    def fk(s,wp,wq,bend):
        """wp, wq: wrist. bend: dict bone -> list of (axis in hand space, degrees). Returns bone places and turns"""
        n=len(s.B); P=np.zeros((n,3)); G=np.zeros((n,4)); P[0],G[0]=wp,wq
        for i in range(1,n):
            p=s.par[i]; P[i]=P[p]+qr(G[p],s.off[i]); q=s.loc[i]; b=bend.get(s.B[i])
            if b is not None: q=qm(q,b)
            G[i]=qn(qm(G[p],q))
        return P,G
    def axis(s,b,a):   # axis a of the hand space in the bone space of b (rest pose)
        i=s.ix[b]; return qr(qi(s.RQ[i]),qr(s.RQ[0],a))
    def bends(s,x):
        """x: 4 fingers x (root bend, side, middle bend, end bend) + thumb (root bend, root spread, root roll, middle, end), degrees added to the rest pose"""
        o={}; k=s.k
        for j,f in enumerate(FN):
            a,b,c,d=x[4*j:4*j+4]; n1,n2,n3=('%s_0%d_%s'%(f,i,k) for i in(1,2,3)); o[n1]=qm(qa(s.axis(n1,s.palm),b),qa(s.axis(n1,s.ax),a)); o[n2]=qa(s.axis(n2,s.ax),c); o[n3]=qa(s.axis(n3,s.ax),d)
        t=x[16:21]; n1,n2,n3=('thumb_0%d_%s'%(i,k) for i in(1,2,3)); P=lambda n:s.RP[s.ix[n]]; ta=unit(P(n2)-P(n1)); pd=s.palmdir('thumb'); fx=unit(np.cross(unit(P(n3)-P(n2)),pd)); loc=lambda n,v:qr(qi(s.RQ[s.ix[n]]),v)
        o[n1]=qm(qa(loc(n1,fx),t[0]),qm(qa(loc(n1,pd),t[1]),qa(loc(n1,ta),t[2]))); o[n2]=qa(loc(n2,fx),t[3]); o[n3]=qa(loc(n3,fx),t[4]); return o
    def skin(s,P,G,sel=None):
        sel=np.arange(len(s.V)) if sel is None else sel; O=np.zeros((len(sel),3)); V=s.V[sel]; M=s.M[sel]
        for b in s.use:
            m=np.nonzero(M[:,b]>0)[0]
            if len(m): q=qm(G[b],qi(s.RQ[b])); O[m]+=(P[b]+qr(np.broadcast_to(q,(len(m),4)),V[m]-s.RP[b]))*M[m,b][:,None]
        return O
def wrist_angles(E,W,Q,H):
    """bend to the palm (+) / back (-) and to the thumb (+) / little finger (-), degrees. E elbow, W wrist, Q turn of the hand, H Hand"""
    a=unit(W-E); f,sd,p=(qr(Q,x) for x in(H.f,H.sd,H.palm)); return np.degrees(np.arctan2(-(a*p).sum(-1),(a*f).sum(-1))),np.degrees(np.arctan2(-(a*sd).sum(-1),(a*f).sum(-1)))
def elbow(S,W,a,b,sw,k,down=np.array([0,0,-1.])):
    """elbow of a two-bone arm. sw: degrees, 0 = elbow straight down, + = away from the body"""
    d=W-S; D=np.minimum(np.linalg.norm(d,axis=-1,keepdims=True),(a+b)*.995); d=unit(d); x=(a*a-b*b+D*D)/(2*D); y=np.sqrt(np.maximum(a*a-x*x,0)); dn=np.broadcast_to(down,d.shape); e0=unit(dn-d*(dn*d).sum(-1,keepdims=True)); out=np.cross(d,e0); s_=1 if k=='l' else -1; out=out*np.where((out[...,:1]*s_)>0,1,-1); r=np.radians(np.asarray(sw))[...,None]; return S+d*x+(e0*np.cos(r)+out*np.sin(r))*y
def pen(H,V):
    """depth of each skin point inside the board (cm, 0 = outside). V in board space"""
    u,v,n=V.T; edge=np.minimum(HALF[0]-abs(u),HALF[1]-abs(v)); th=(H.part=='thumb')&(H.seg>=2); fi=np.isin(H.part,FN); top=np.where(abs(u)<PAPER,TOP,TOPB); d=np.where(th,top-n,np.where(fi,n-LOW,np.minimum(n-LOW,top-n))); return np.maximum(np.minimum(d,edge),0)
def cross_(V,E):
    """how far inside the outline of the board the skin goes through the plane of the board (cm; 0 = it passes outside the edge)"""
    a,b=V[E[:,0]],V[E[:,1]]; m=(a[:,2]>0)!=(b[:,2]>0); a,b=a[m],b[m]
    if not len(a): return np.zeros(1)
    t=(a[:,2]/(a[:,2]-b[:,2]))[:,None]; p=a+(b-a)*t; return np.maximum(np.minimum(HALF[0]-abs(p[:,0]),HALF[1]-abs(p[:,1])),0)
def contact(H,V):
    """gap of each pad to its side of the board (cm; + = in the air, - = in the board)"""
    o={}
    for f,p in H.pad.items():
        u,v,n=V[p].T; o[f]=float((n-np.where(abs(u)<PAPER,TOP,TOPB)).min()) if f=='thumb' else float((LOW-n).min())
    return o
def tonal(B,p): return qr(np.broadcast_to(qi(B[1]),p.shape[:-1]+(4,)),p-B[0])   # component space -> board space
def toworld(B,p): return B[0]+qr(np.broadcast_to(B[1],p.shape[:-1]+(4,)),p)
def board(c,h,tilt,roll=0.):
    """board pose from middle, heading (horizontal), tilt of the page (0 = flat, 90 = upright), roll about the page direction"""
    h=unit(np.asarray(h,float)*[1,1,0]); up=np.array([0,0,1.]); u=np.cross(h,up); t=np.radians(tilt); v=np.cos(t)*h+np.sin(t)*up; n=np.cross(u,v); r=np.radians(roll); u,n=u*np.cos(r)+n*np.sin(r),n*np.cos(r)-u*np.sin(r); return np.asarray(c,float),qn(mq(np.stack([u,v,n],1)))
def solve(H,B,S,a,b,place=-9.,inw=24.,sw=20.,under=5.,seed=0,verbose=True,fix=None,curlp=(4,0,6,3),start=None,extra=()):
    """H: Hand; B board; S shoulder; a,b arm lengths. place: v of the middle finger root; inw: first guess of the finger direction, degrees to the middle of the page. Result: wrist and turn in board space, bends, elbow swing"""
    k=H.k; s_=1. if k=='l' else -1.; r=np.radians(inw); f0=np.array([-s_*np.sin(r),np.cos(r),0.]); pn=np.array([0,0,1.]); Rb=np.stack([H.f,H.palm,np.cross(H.f,H.palm)],1); Rw=np.stack([f0,pn,np.cross(f0,pn)],1); q0=qn(mq(Rw@Rb.T)); m1=H.ix['middle_01_'+k]; w0=np.array([s_*(HALF[0]-1.),place,-2.2])-qr(q0,qr(qi(H.RQ[0]),H.RP[m1]-H.RP[0]))
    rng=np.random.default_rng(seed); fv=np.nonzero(H.part!='x')[0]; pads=np.concatenate(list(H.pad.values())); web_=np.nonzero(((H.part=='palm')|(H.seg<=2))&(np.minimum.reduce([np.linalg.norm(H.V-H.RP[H.ix[n+'_'+k]],axis=1) for n in('thumb_01','thumb_02','index_01')])<4.5))[0]; sub=np.unique(np.concatenate([rng.choice(len(H.V),900,False),pads,web_,np.asarray(extra,int)])); Es=None; inv={v:i for i,v in enumerate(sub)}; mm=-np.ones(len(H.V),int); mm[sub]=np.arange(len(sub)); Es=mm[H.E]; Es=Es[(Es>=0).all(1)]; pi={f:np.array([inv[x] for x in p]) for f,p in H.pad.items()}
    class T: pass
    h2=T(); h2.part=H.part[sub]; h2.seg=H.seg[sub]; pr=np.tile(np.array(curlp,float),4); pr=np.r_[pr,[0,0,0,0,5]]; pw=np.r_[np.tile([.03,.12,.035,.05],4),[.04,.04,.06,.05,.05]]; Sb=tonal(B,S); dn=qr(qi(B[1]),np.array([0,0,-1.]))
    def un(x): return w0+x[:3],qn(qm(np.r_[RR.from_rotvec(x[3:6]).as_quat()],q0)),x[6:27],x[27]*10
    def pose(x):
        w,q,bx,sg=un(x); P,G=H.fk(w,q,H.bends(bx)); return w,q,bx,sg,P,G
    def res(x):
        w,q,bx,sg,P,G=pose(x); V=H.skin(P,G,sub); E=elbow_b(Sb,w,a,b,sg,k,dn,B); fl,dv=wrist_angles(E,w,q,H); d=pen(h2,V); o=[]
        for j,f in enumerate(('index','middle','ring','pinky','thumb')):
            n=V[pi[f]]; g=(np.sort(LOW-n[:,2])[:4].mean()-.0) if f!='thumb' else np.sort(n[:,2]-np.where(abs(n[:,0])<PAPER,TOP,TOPB))[:4].mean(); o.append(6*(g+.03)); mu=n.mean(0); o.append(1.5*max(0,abs(mu[0])-(HALF[0]-1.2))); 
            i=H.ix[f+'_03_'+k]; nn=qr(qm(G[i],qi(H.RQ[i])),H.palmdir(f)); o.append(1.2*(1-nn[2]*(1 if f!='thumb' else -1)))   # the pad lies flat on the board
        web=V[(h2.part!='thumb')|(h2.seg<2)]; o+=[1.2*max(0,abs(fl+2)-6),2.*max(0,abs(dv)-3),.12*(fl+2),.2*dv,.25*(P[m1][1]-place),.05*(sg-sw)]; o+=list(5*np.sqrt(np.sort(d**2)[::-1][:60]+1e-10)); cr=np.sort(cross_(V,Es))[::-1][:12]; o+=list(4.*np.r_[cr,np.zeros(12-len(cr))]); o+=list((bx-pr)*pw); 
        fi=[P[H.ix[f'{f}_02_{k}']] for f in FN]; o+=[(.8*max(0,1.75-np.linalg.norm(fi[i+1]-fi[i]))+.8*max(0,np.linalg.norm(fi[i+1]-fi[i])-2.05)) for i in range(3)]; e3=[P[H.ix[f'{f}_03_{k}']] for f in FN]; o+=[1.5*max(0,np.linalg.norm(e3[i+1]-e3[i])-1.85) for i in range(3)]; o+=[1.5*max(0,1.6-np.linalg.norm(e3[i+1]-e3[i])) for i in range(3)]; return np.array(o,float)   # the fingers lie side by side, as in the photographs
    lo=np.r_[[-8]*3,[-1.3]*3,np.tile([-25,-9,-18,-15],4),[-30,-30,-35,-15,-20],[-1]]; hi=np.r_[[8]*3,[1.3]*3,np.tile([55,9,55,35],4),[35,30,35,40,45],[7]]; x0=np.r_[np.zeros(6),pr,[sw/10]]; x0=x0 if start is None else np.clip(start,lo+1e-6,hi-1e-6); X=least_squares(res,x0,bounds=(lo,hi),x_scale=np.r_[[1]*3,[.2]*3,[12]*21,[1]],diff_step=1e-4,max_nfev=120 if start is None else 60); x=X.x; w,q,bx,sg,P,G=pose(x); V=H.skin(P,G); E=elbow_b(Sb,w,a,b,sg,k,dn,B); fl,dv=wrist_angles(E,w,q,H); d=pen(H,V); c=contact(H,V); cr=cross_(V,H.E).max()
    if verbose: print(k,'cost %.2f'%X.cost,'wrist bend %.0f side %.0f swing %.0f'%(fl,dv,sg),'gaps',{f:round(g,2) for f,g in c.items()},'deepest %.2f (%d points > .1) through the board %.2f'%(d.max(),(d>.1).sum(),cr),'\n  bends',bx.round().astype(int).tolist(),'wrist',w.round(1),'pads',{f:V[p].mean(0).round(1).tolist() for f,p in H.pad.items()})
    return dict(k=k,w=w,q=q,x=bx,sw=float(sg),V=V,P=P,G=G,full=x)
def elbow_b(S,W,a,b,sw,k,dn,B):   # elbow() with "down" and "outwards" in board space
    d=W-S; D=min(np.linalg.norm(d),(a+b)*.995); d=unit(d); x=(a*a-b*b+D*D)/(2*D); y=np.sqrt(max(a*a-x*x,0)); e0=unit(dn-d*(dn@d)); out=np.cross(d,e0); out=out*(1 if out[0]*(1 if k=='l' else -1)>0 else -1); r=np.radians(sw); return S+d*x+(e0*np.cos(r)+out*np.sin(r))*y
