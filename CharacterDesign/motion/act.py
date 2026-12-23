"""act.py (plain Python, numpy): small hand-made actions on top of MetaHuman's own idle.
Tools: quaternions (x,y,z,w), Rig (forward kinematics of the real person), arm IK with hand direction, soft timing. The takes are in takes.py.
Component space of a MetaHuman body: +X = the person's LEFT, +Y = front, +Z = up, cm."""
import numpy as np,json
def qn(q): return q/np.linalg.norm(q,axis=-1,keepdims=True)
def qm(a,b):
    a,b=np.broadcast_arrays(a,b); x1,y1,z1,w1=np.moveaxis(a,-1,0); x2,y2,z2,w2=np.moveaxis(b,-1,0)
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
def qi(q): return q*np.array([-1,-1,-1,1.])
def qr(q,v):
    v=np.asarray(v,float); u=q[...,:3]; t=2*np.cross(u,np.broadcast_to(v,u.shape)); return v+q[...,3:]*t+np.cross(u,t)
def qa(ax,deg):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax,axis=-1,keepdims=True); h=np.radians(np.asarray(deg,float))/2; return np.concatenate([ax*np.sin(h)[...,None],np.cos(h)[...,None]],-1) if np.ndim(h) else np.r_[ax*np.sin(h),np.cos(h)]
def slerp(a,b,t):
    t=np.asarray(t,float)[...,None]; a,b=np.broadcast_arrays(a,b); d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=np.clip(abs(d),0,1); o=np.arccos(d); s=np.sin(o); small=s<1e-5; s=np.where(small,1,s)
    return qn(np.where(small,a*(1-t)+b*t,(np.sin((1-t)*o)*a+np.sin(t*o)*b)/s))
def mq(M):
    M=np.asarray(M); t=np.trace(M)
    if t>0: s=2*np.sqrt(t+1); return np.array([(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s,s/4])
    i=int(np.argmax(np.diag(M))); j,k=(i+1)%3,(i+2)%3; s=2*np.sqrt(1+M[i,i]-M[j,j]-M[k,k]); q=np.zeros(4); q[i]=s/4; q[j]=(M[j,i]+M[i,j])/s; q[k]=(M[k,i]+M[i,k])/s; q[3]=(M[k,j]-M[j,k])/s; return q
unit=lambda v:np.asarray(v,float)/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def frame(a,b): a=unit(a); b=unit(np.asarray(b)-a*np.dot(a,b)); return np.stack([a,b,np.cross(a,b)],1)   # columns: main, second, third
def ease(t,a,b):   # minimum-jerk step from a to b
    x=np.clip((np.asarray(t,float)-a)/(b-a),0,1); return x**3*(10-15*x+6*x*x)
def bump(t,a,b,c,d): return ease(t,a,b)*(1-ease(t,c,d))
class Rig:
    def __init__(s,skel,anim):
        S=json.load(open(skel)); A=json.load(open(anim)); s.fps=A['fps']; s.t0=A.get('t0',0.); s.N=[n for n in S['N'] if n in A['D']]; s.ix={n:i for i,n in enumerate(s.N)}; par=dict(zip(S['N'],S['par'])); s.par=[s.ix.get(par[n],-1) for n in s.N]; s.S=S
        D=np.array([A['D'][n] for n in s.N]).transpose(1,0,2); s.T=D[...,:3].copy(); s.Q=qn(D[...,3:]); s.n=len(D); s.t=np.arange(s.n)/s.fps; s.off=np.array([S['loc'][n][:3] for n in s.N]); s.trk={}
        for n in('root','pelvis'): s.off_anim=None
    def fk(s,Q=None,f=None):
        """global positions and rotations; offsets of the real body, pelvis moves with the animation"""
        Q=s.Q if Q is None else Q; Q=Q if f is None else Q[f:f+1]; m=len(Q); P=np.zeros((m,len(s.N),3)); G=np.zeros((m,len(s.N),4)); T=s.T if f is None else s.T[f:f+1]
        for i,p in enumerate(s.par):
            o=np.broadcast_to(s.off[i],(m,3))
            if s.N[i]=='pelvis': o=o+(T[:,i]-(s.Tp if getattr(s,'Tp',None) is not None else s.T[:1,i]))
            if p<0: P[:,i]=o; G[:,i]=Q[:,i]
            else: P[:,i]=P[:,p]+qr(G[:,p],o); G[:,i]=qn(qm(G[:,p],Q[:,i]))
        return P,G
    def add(s,bone,ax,deg):
        """turn a bone about an axis of the component space (its position in the parent stays)"""
        P,G=s.fk(); i=s.ix[bone]; p=s.par[i]; g=qm(qa(np.broadcast_to(ax,(s.n,3)),np.broadcast_to(deg,(s.n,))),G[:,i]); s.Q[:,i]=qn(qm(qi(G[:,p]),g))
    def handbasis(s,k,G,P):
        """rest basis of the hand in its bone space: fingers, PALM side"""
        i=s.ix; h=i['hand_'+k]; q=qi(G[0,h]); fd=qr(q,P[0,i['middle_01_'+k]]-P[0,h]); sd=qr(q,P[0,i['index_01_'+k]]-P[0,i['pinky_01_'+k]]); fd=unit(fd); nd=unit(np.cross(fd,sd))*(1 if k=='r' else -1); return fd,nd
    def reach(s,k,W,elbow,fing,back):
        """W (n,3) wrist; elbow (3) direction hint; fing, back (n,3): direction of the fingers and of the back of the hand. Returns local rotations of upperarm, lowerarm, hand for each frame"""
        P,G=s.fk(); i=s.ix; u,l,h=(i[x+k] for x in('upperarm_','lowerarm_','hand_')); c=s.par[u]; out=np.zeros((s.n,3,4)); fd,nd=s.handbasis(k,G,P); Hb=frame(fd,nd); elbow=np.broadcast_to(elbow,(s.n,3)); fing=np.broadcast_to(fing,(s.n,3)); back=np.broadcast_to(back,(s.n,3))
        for f in range(s.n):
            S,E,H=P[f,u],P[f,l],P[f,h]; a=np.linalg.norm(E-S); b=np.linalg.norm(H-E); d=W[f]-S; D=min(np.linalg.norm(d),(a+b)*.995); d=unit(d); x=(a*a-b*b+D*D)/(2*D); y=np.sqrt(max(a*a-x*x,0)); e=unit(elbow[f]-d*np.dot(elbow[f],d)); E2=S+d*x+e*y; H2=S+d*D
            n0=unit(np.cross(E-S,H-E)); n1=unit(np.cross(E2-S,H2-E2)); fr=lambda v,n:frame(v,n); U=fr(E2-S,n1)@fr(E-S,n0).T; L=fr(H2-E2,n1)@fr(H-E,n0).T; gu=qn(qm(mq(U),G[f,u])); gl=qn(qm(mq(L),G[f,l])); gh=qn(mq(frame(fing[f],-back[f])@Hb.T)); out[f]=np.stack([qm(qi(G[f,c]),gu),qm(qi(gu),gl),qm(qi(gl),gh)])
        return qn(out)
    def blend(s,k,R,w,lag=(0,.03,.08)):
        """R of reach(); w(t) 0..1 ; the hand comes a little later than the upper arm"""
        for j,x in enumerate(('upperarm_','lowerarm_','hand_')): i=s.ix[x+k]; s.Q[:,i]=slerp(s.Q[:,i],R[:,j],w(s.t-lag[j]))
    def curl(s,k,deg,w):
        """deg: dict finger -> (d1,d2,d3) flexion in degrees, added to the idle"""
        P,G=s.fk(); fd,nd=s.handbasis(k,G,P); h=s.ix['hand_'+k]
        for f,v in deg.items():
            for j,d in enumerate(v):
                b=f'{f}_0{j+1}_{k}'; i=s.ix[b]; q=qm(qi(G[0,i]),G[0,h]); side=unit(np.cross(fd,nd)); ax=qr(q,side)   # flexion axis in the bone space
                s.Q[:,i]=qn(qm(s.Q[:,i],qa(np.broadcast_to(ax,(s.n,3)),d*w(s.t-.05))))
    def save(s,out,face=None,meta=None):
        json.dump(dict(fps=s.fps,n=s.n,bones={n:np.round(np.concatenate([s.T[:,i],s.Q[:,i]],1),6).tolist() for n,i in s.ix.items()},curves=face or {},meta=meta or {}),open(out,'w'))
