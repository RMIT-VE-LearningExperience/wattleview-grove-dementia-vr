"""retarget.py (plain Python): recorded human movement (Rocketbox, npz of _mocap/tools/dump.py) -> joints of one of our persons.
All Rocketbox clips start in the same relaxed standing pose (frame 0). Reference of the person = the approved stance (rig frame 0).
Spine, neck, head, shoulders, legs: turn of the recording is added to the stance. Arms: added near the hanging pose, absolute direction when the arm is up. Fingers: absolute, in the space of the palm. Feet: IK to the recorded ankle path."""
import numpy as np
from act import *
MO='/path/to/mocap/npz/'; F=np.diag([1.,-1.,1.])   # recording: left +X, front -Y, up +Z (right-handed) -> component space of Unreal
FI=dict(thumb=0,index=1,middle=2,ring=3,pinky=4)
def mq_all(M):   # rotation matrices (...,3,3) -> quaternions, continuous in time (axis 0)
    s=M.shape[:-2]; q=np.array([mq(m) for m in M.reshape(-1,3,3)]).reshape(s+(4,))
    for f in range(1,len(q)): q[f]=np.where((q[f]*q[f-1]).sum(-1,keepdims=True)<0,-q[f],q[f])
    return qn(q)
class Clip:
    def __init__(s,name,t0=0.,t1=None,speed=1.,fps=30):
        z=np.load(MO+name+'.npz'); N=[str(n).replace('Bip01 ','') for n in z['N']]; M=z['M'].astype(float); K=[i for i,n in enumerate(N) if n in('Pelvis','Spine','Spine1','Spine2','Neck','Head','HeadNub') or n[:2] in('L ','R ')]; s.N=[N[i] for i in K]; s.ix={n:i for i,n in enumerate(s.N)}
        M=M[:,K]; P=M[...,:3,3]@F*100; R=M[...,:3,:3]; R=R/np.linalg.norm(R,axis=-2,keepdims=True); R=F@R@F; Q=mq_all(R); s.P0,s.Q0=P[0].copy(),Q[0].copy()
        a=t0*30; b=(len(P)-1 if t1 is None else min(t1*30,len(P)-1)); n=int((b-a)/speed)+1; x=np.clip(a+np.arange(n)*speed,0,len(P)-1); i=np.minimum(x.astype(int),len(P)-2); u=x-i; s.P=P[i]*(1-u)[:,None,None]+P[i+1]*u[:,None,None]; s.Q=slerp(Q[i],Q[i+1],np.repeat(u[:,None],len(K),1)); s.n=n; s.fps=30
    def d(s,n): i=s.ix[n]; return qm(s.Q[:,i],qi(s.Q0[i]))   # turn since the reference pose
def handframe(P,h,i,m,p):   # palm frame: fingers, side (index to little finger)
    return frame(P[m]-P[h],P[p]-P[i])
def ang(q): return np.degrees(2*np.arccos(np.clip(abs(q[...,3]),0,1)))
def smooth(x,s):
    k=int(3*s)+1; w=np.exp(-.5*(np.arange(-k,k+1)/s)**2); w/=w.sum(); return np.apply_along_axis(lambda v:np.convolve(np.pad(v,k,'edge'),w,'valid'),0,x)
def apply(r,c,arm=1.,spine=1.,neck=1.,legs=True,fingers=1.,ref=0,travel=True,lift=0.,footz=1.,absolute=(12.,45.),free=0.):
    """r: Rig of the person (its frame ref is the stance); c: Clip. Returns the rig with the new movement. arm/spine/neck: size of the movement. free: 1 = the arms hang as in the recording, also when the trunk bends less (spine < 1)"""
    P,G=r.fk(f=ref); P0,G0=P[0],G[0]; ix=r.ix; n=c.n; I=np.array([0,0,0,1.]); T0=r.T[ref].copy(); L0=r.Q[ref].copy(); r.n=n; r.t=np.arange(n)/r.fps; r.T=np.repeat(T0[None],n,0); r.Tp=T0[ix['pelvis']].copy(); GT={}   # Tp: the stance is the origin, also when the first frame is far from it
    sc=lambda q,k: q if np.isscalar(k) and k==1 else slerp(np.broadcast_to(I,q.shape),q,np.broadcast_to(np.asarray(k(r.t) if callable(k) else k,float),(len(q),))); mid=lambda a,b,u:slerp(a,b,np.full(len(a),u)); D={k:c.d(k) for k in c.N}
    pel=D['Pelvis']; rel=lambda q,k:qm(pel,sc(qm(qi(pel),q),k))   # size of the movement measured from the pelvis
    s0,s1,s2=(rel(D[k],spine) for k in('Spine','Spine1','Spine2')); nk=qm(s2,sc(qm(qi(s2),qm(s2,qm(qi(D['Spine2']),D['Neck']))),neck)); hd=qm(nk,sc(qm(qi(D['Neck']),D['Head']),neck))
    G1=dict(pelvis=pel,spine_01=mid(pel,s0,.6),spine_02=s0,spine_03=mid(s0,s1,.6),spine_04=mid(s1,s2,.5),spine_05=s2,neck_01=mid(s2,nk,.8),neck_02=mid(nk,hd,.5),head=hd)
    for b,q in G1.items(): GT[b]=qm(q,G0[ix[b]])
    p0=c.P0; info={}
    for k,K in(('l','L '),('r','R ')):
        cs=c.ix; S=lambda x:cs[K+x]; fix=qm(s2,qi(D['Spine2']))   # the same change of the trunk also moves the arms
        fix0=fix; cl=qm(fix,D[K+'Clavicle']); GT['clavicle_'+k]=qm(cl,G0[ix['clavicle_'+k]])
        if free: fix=slerp(fix,np.broadcast_to(I,fix.shape),np.full(n,float(free)))
        # anatomical frames of both persons in their reference pose
        t=[ix[x+k] for x in('upperarm_','lowerarm_','hand_')]; s=[S(x) for x in('UpperArm','Forearm','Hand')]; hs=np.cross(p0[s[1]]-p0[s[0]],p0[s[2]]-p0[s[1]]); ht=np.cross(P0[t[1]]-P0[t[0]],P0[t[2]]-P0[t[1]])
        As=[frame(p0[s[1]]-p0[s[0]],hs),frame(p0[s[2]]-p0[s[1]],hs),handframe(p0,s[2],S('Finger1'),S('Finger2'),S('Finger4'))]; At=[frame(P0[t[1]]-P0[t[0]],ht),frame(P0[t[2]]-P0[t[1]],ht),handframe(P0,t[2],ix['index_01_'+k],ix['middle_01_'+k],ix['pinky_01_'+k])]; off=[mq(a@b.T) for a,b in zip(As,At)]   # turn from our stance to the stance of the recording
        w=np.maximum(ang(qm(qi(cl),qm(fix,D[K+'UpperArm']))),.6*ang(qm(qi(qm(fix,D[K+'UpperArm'])),qm(fix,D[K+'Forearm'])))); w=ease(w,*absolute); w=np.clip(smooth(w[:,None],4)[:,0],0,1); info[k]=(ang(np.array(off)).round(0),w.max().round(2))
        H={}
        for x,b,o in zip(('UpperArm','Forearm','Hand'),('upperarm_','lowerarm_','hand_'),off):
            q=qm(fix,D[K+x]); q=qm(q,slerp(np.broadcast_to(I,(n,4)),np.broadcast_to(o,(n,4)),w)); q=qm(cl,sc(qm(qi(cl),q),arm)); H[b]=q; GT[b+k]=qm(q,G0[ix[b+k]])
        hq=H['hand_']; hsrc=qm(fix,D[K+'Hand'])
        for fn,j in FI.items():
            m=f'{fn}_metacarpal_{k}'
            if m in ix: GT[m]=qm(hq,G0[ix[m]])
            for a in range(3):
                b=f'{fn}_0{a+1}_{k}'; x=f'Finger{j}'+('' if a==0 else str(a)); y=f'Finger{j}'+(str(a+1) if a<2 else 'Nub'); dq=qm(qi(D[K+'Hand']),D[K+x])   # turn of the phalanx in the palm space of the recording since frame 0
                vs=p0[S(y)]-p0[S(x)]; it=ix[b]; vt=(P0[ix[f'{fn}_0{a+2}_{k}']]-P0[it]) if a<2 else qr(G0[it],qr(qi(G0[ix[f'{fn}_02_{k}']]),P0[it]-P0[ix[f'{fn}_02_{k}']]))
                fs=As[2].T@frame(vs,As[2][:,1]); ft=At[2].T@frame(vt,At[2][:,1])   # phalanx frames inside the palm
                if fn=='thumb': o2=I
                else: o2=mq(At[2]@fs@ft.T@At[2].T)   # our finger takes the curl of the recording also in the reference
                # the palm turn: component space at frame 0 of the recording -> ours
                cv=mq(At[2]@As[2].T); dq2=qm(qm(cv,dq),qi(cv)); dq2=sc(dq2,fingers); GT[b]=qm(hq,qm(dq2,qm(o2,G0[it])))
    # legs
    leg=lambda P,h,a:abs(P[h][2]-P[a][2]); k0=leg(P0,ix['thigh_l'],ix['foot_l'])/leg(p0,c.ix['L Thigh'],c.ix['L Foot']); dp=(c.P[:,c.ix['Pelvis']]-p0[c.ix['Pelvis']])*k0; dp=dp if travel else dp*[0,0,1]; r.T[:,ix['pelvis']]=T0[ix['pelvis']]+qr(np.broadcast_to(qi(G0[ix['root']]) if 'root' in ix else I,(n,4)),dp)
    for k,K in(('l','L '),('r','R ')):
        for x,b in(('Thigh','thigh_'),('Calf','calf_'),('Foot','foot_'),('Toe0','ball_')): GT[b+k]=qm(D[K+x],G0[ix[b+k]])
    names=set(GT)
    def localise():
        Q=np.zeros((n,len(r.N),4)); GG=np.zeros_like(Q)
        for i,p in enumerate(r.par):
            nm=r.N[i]
            if nm in names: GG[:,i]=GT[nm]; Q[:,i]=GT[nm] if p<0 else qn(qm(qi(GG[:,p]),GG[:,i]))
            else: Q[:,i]=L0[i]; GG[:,i]=Q[:,i] if p<0 else qn(qm(GG[:,p],Q[:,i]))
        for f in range(1,n): Q[f]=np.where((Q[f]*Q[f-1]).sum(-1,keepdims=True)<0,-Q[f],Q[f])
        return Q
    r.Q=localise()
    if legs:
        for k,K in(('l','L '),('r','R ')):
            Pn,Gn=r.fk(); h,kn,an=(ix[x+k] for x in('thigh_','calf_','foot_')); da=(c.P[:,c.ix[K+'Foot']]-p0[c.ix[K+'Foot']])*k0; da=da if travel else da-(c.P[:,c.ix['Pelvis']]-p0[c.ix['Pelvis']])*k0*[1,1,0]; da=da*[1,1,footz]; W=P0[an]+da; W[:,2]+=lift
            S,E,A=Pn[:,h],Pn[:,kn],Pn[:,an]; a=np.linalg.norm(E-S,axis=1); b=np.linalg.norm(A-E,axis=1); d=W-S; L=np.linalg.norm(d,axis=1); D2=np.minimum(L,(a+b)*.9985); u=d/L[:,None]; x=(a*a-b*b+D2*D2)/(2*D2); y=np.sqrt(np.maximum(a*a-x*x,0)); e0,s0_=P0[kn],P0[h]; u0=unit(P0[an]-s0_); pk=e0-s0_; pk=pk-u0*(pk@u0)+np.array([0,2.,0]); po=qr(D[K+'Thigh'],np.broadcast_to(pk,(n,3))); po=unit(po-u*(po*u).sum(1)[:,None]); E2=S+u*x[:,None]+po*y[:,None]; A2=S+u*D2[:,None]
            def arc(a,b):   # shortest turn from a to b: no roll about the bone (a plane through the knee turns over when the knee is almost straight)
                a,b=unit(a),unit(b); return qn(np.concatenate([np.cross(a,b),1+(a*b).sum(-1,keepdims=True)],-1))
            for B,v1,v0 in(('thigh_',E2-S,E-S),('calf_',A2-E2,A-E)): GT[B+k]=qn(qm(arc(v0,v1),GT[B+k]))
            info['reach_'+k]=round(float((L-(a+b)).max()),1); r.Q=localise()
    r.info=info; return r
def join(parts,fade=.6):
    """parts: [(clip,t0,t1,speed[,fade in])]: one recording from pieces; soft change of pose between pieces (positions and turns), pelvis and feet of the next piece go to the place of the last one."""
    out=None
    for p in parts:
        c=Clip(*p[:4]); fd=p[4] if len(p)>4 else fade
        if out is None: out=c; continue
        k=max(2,int(fd*30)); a=out.P[-k:]; b=c.P; i=[out.ix[x] for x in('L Foot','R Foot')]; sh=(a[-1][i]-b[k-1][i]).mean(0)*[1,1,0]; b=b+sh; u=ease(np.arange(k),-.5,k-.5)
        Pm=a*(1-u)[:,None,None]+b[:k]*u[:,None,None]; Qm=slerp(out.Q[-k:],c.Q[:k],np.repeat(u[:,None],a.shape[1],1)); out.P=np.concatenate([out.P[:-k],Pm,b[k:]]); Q=np.concatenate([out.Q[:-k],Qm,c.Q[k:]])
        for f in range(1,len(Q)): Q[f]=np.where((Q[f]*Q[f-1]).sum(-1,keepdims=True)<0,-Q[f],Q[f])
        out.Q=Q; out.n=len(Q)
    return out
def swingtwist(q,ax):
    d=(q[...,:3]*ax).sum(-1); t=np.stack([ax[0]*d,ax[1]*d,ax[2]*d,q[...,3]],-1); t=qn(t); return qm(q,qi(t)),t
def report(r,label=''):
    """numbers of the movement: shoulder travel, wrist bend and turn, finger change, foot slide, top speed, smoothness"""
    P,G=r.fk(); i=r.ix; o=[]
    for k in 'lr':
        c=G[:,i['clavicle_'+k]]; s5=G[:,i['spine_05']]; loc=qm(qi(s5),c); cl=ang(qm(qi(loc[:1]),loc)).max(); g=qm(qi(G[:,i['lowerarm_'+k]]),G[:,i['hand_'+k]]); d=qm(qi(g[:1]),g); ax=unit(qr(qi(G[0,i['lowerarm_'+k]]),P[0,i['hand_'+k]]-P[0,i['lowerarm_'+k]])); fo=P[:,i['middle_01_'+k]]-P[:,i['hand_'+k]]; ar=P[:,i['hand_'+k]]-P[:,i['lowerarm_'+k]]; bend=np.degrees(np.arccos(np.clip((unit(fo)*unit(ar)).sum(-1),-1,1))); dd=qm(qm(G[:,i['lowerarm_'+k]],d),qi(G[:,i['lowerarm_'+k]])); _,tw=swingtwist(qm(g,qi(g[:1])),ax); tw=np.degrees(2*np.arctan2((tw[:,:3]@ax),tw[:,3])); tw=(tw+180)%360-180
        el=np.degrees(np.arccos(np.clip((unit(P[:,i['lowerarm_'+k]]-P[:,i['upperarm_'+k]])*unit(ar)).sum(-1),-1,1))); fi=max(ang(qm(qi(r.Q[:1,i[f+'_02_'+k]]),r.Q[:,i[f+'_02_'+k]])).max() for f in('index','middle','ring','pinky')); v=np.linalg.norm(np.diff(P[:,i['hand_'+k]],axis=0),axis=1)*r.fps; q=P[:,i['foot_'+k]]; low=q[1:,2]<q[:,2].min()+.6; vf=np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1)*r.fps
        th=qm(G[:,i['thigh_'+k]],qi(G[:1,i['thigh_'+k]])); _,rt=swingtwist(th,unit(P[0,i['calf_'+k]]-P[0,i['thigh_'+k]])); pv=qm(G[:,i['pelvis']],qi(G[:1,i['pelvis']])); _,pt=swingtwist(pv,np.array([0,0,1.])); roll=ang(qm(qi(pt),rt)).max()
        o.append(f"{k}: thigh roll {roll:.0f} shoulder {cl:.0f} wrist bend {bend.min():.0f}..{bend.max():.0f} turn {tw.min():.0f}..{tw.max():.0f} elbow {el.min():.0f}..{el.max():.0f} finger {fi:.0f} hand speed {v.max():.0f}@{v.argmax()/r.fps:.1f}s foot slide {vf[low].max() if low.any() else 0:.0f} ankle z {q[:,2].min():.1f}..{q[:,2].max():.1f}")
    print(label,'n',r.n,'\n  '+'\n  '.join(o))
def relax(r,flex=(-1,-1),dev=(-3,-3),palm=(95,95),inward=(2.5,2.5)):
    """correct the standing arms before the transfer (the MetaHuman idle holds the wrists bent back 8-15 deg, turned to the thumb, arms wide). left, right: wrist bend to the palm, to the thumb side, direction of the palm (90 = to the thigh), upper arm nearer to the body"""
    for j,k in enumerate('lr'):
        i=r.ix; u,l,h=(i[x+k] for x in('upperarm_','lowerarm_','hand_')); sg=1 if k=='l' else -1; a0=np.radians
        P,G=r.fk(f=0); g=qm(qa((0,1,0),sg*inward[j]),G[0,u])
        d=qm(qi(G[0,u]),g); r.Q[:,u]=qn(qm(r.Q[:,u],d))   # constant turn in the space of the bone
        P,G=r.fk(f=0); P=P[0]; a=unit(P[h]-P[l]); m=unit(P[i['middle_01_'+k]]-P[h]); sd=P[i['index_01_'+k]]-P[i['pinky_01_'+k]]; pn=unit(np.cross(m,unit(sd))); c=P[i['middle_03_'+k]]-P[i['middle_01_'+k]]; pn=pn if c@pn>0 else -pn
        inw=np.array([-sg,0,0.]); p=a0(palm[j]); pt=inw*np.sin(p)+np.array([0,1.,0])*np.cos(p); pt=unit(pt-a*(a@pt)); th=np.cross(a,pt); th=th if th@sd>0 else -th; mt=unit(a+np.tan(a0(flex[j]))*pt+np.tan(a0(dev[j]))*th); R=mq(frame(mt,pt)@frame(m,pn).T); g=qm(R,G[0,h]); r.Q[:,h]=qn(qm(r.Q[:,h],qm(qi(G[0,h]),g)))
    return r
OPEN=dict(index=(-9,-13,-13),middle=(-7,-20,-14),ring=(-8,-19,-17),pinky=(-9,-14,-16))   # degrees from MetaHuman's own relaxed hand to a loosely open hand (never flat: the bend grows from the index to the little finger)
def hands(r,rest,size=1.,lift=(18.,55.),spread=3.5,live=2.2,seed=3,curl=0.,close=0.):
    """fingers: MetaHuman's own relaxed hand instead of the recording (Rocketbox fingers are stiff: middle finger straight, ring finger bent). The hand opens softly when the forearm lifts, one finger after the other, with a small slow life of each finger. rest: Rig before apply() (frame 0 = relaxed hand). curl: more bend of all fingers in degrees (an old, tired hand); close: fingers nearer together, degrees"""
    ix=r.ix; P,G=r.fk(); P0,G0=rest.fk(f=0); P0,G0=P0[0],G0[0]; g=np.random.default_rng(seed); o=[]
    for k in 'lr':
        h=ix['hand_'+k]; a=unit(P[:,h]-P[:,ix['lowerarm_'+k]]); el=np.degrees(np.arccos(np.clip(-a[:,2],-1,1))); w=smooth(ease(el,*lift)[:,None],4)[:,0]*size; o.append(round(float(w.max()),2))
        fd=unit(P0[ix['middle_01_'+k]]-P0[h]); sd=unit(P0[ix['index_01_'+k]]-P0[ix['pinky_01_'+k]]); nd=np.cross(fd,sd)*(1 if k=='r' else -1); side=unit(np.cross(fd,nd))   # turn about side = bend to the palm
        for j,f in enumerate(('thumb','index','middle','ring','pinky')):
            if f'{f}_metacarpal_{k}' in ix: r.Q[:,ix[f'{f}_metacarpal_{k}']]=rest.Q[0,ix[f'{f}_metacarpal_{k}']]
            lag=int(round(.035*j*r.fps)); wj=np.r_[np.full(lag,w[0]),w[:len(w)-lag]]; m=int(r.n/r.fps/1.3)+3; ns=np.interp(np.arange(r.n),np.linspace(0,r.n,m),g.normal(0,1,m)); ns=smooth(ns[:,None],9)[:,0]*live
            for a in range(3):
                b=ix[f'{f}_0{a+1}_{k}']; q=np.repeat(rest.Q[0,b][None],r.n,0)
                if f=='thumb': dg=ns*(0,.4,.6)[a]
                else: dg=OPEN[f][a]*wj+ns*(.5,1.,.6)[a]+curl*(.7,1.,.6)[a]*(.7,.9,1.05,1.15)[j-1]
                q=qm(q,qa(np.broadcast_to(qr(qi(G0[b]),side),(r.n,3)),dg))
                if a==0 and f!='thumb': q=qm(q,qa(np.broadcast_to(qr(qi(G0[b]),nd),(r.n,3)),(1 if k=='r' else -1)*(spread*wj-close)*(1.2,.2,-.7,-1.6)[j-1]))
                r.Q[:,b]=qn(q)
    r.info['hand open']=o; return r
MH='/path/to/CharacterDesign/motion/data/mh/mhc_mh002_fmn_b_facialloop_%s_s001.json'
def realarms(r,parts,clav=1.):
    """arms, wrists and fingers from recorded MetaHuman performances (hand capture of real persons), all other bones stay.
    parts: [dict(src='happy_f', s0=start in the source, speed, side='lr', on=(a,b), off=(c,d), w=1., fw=None)]; the first part has no on/off: it is the base. w = size of the gesture (upper arm, forearm, wrist), fw = share of the fingers (default 1)"""
    A=('clavicle_','upperarm_','lowerarm_','hand_'); FN=('thumb','index','middle','ring','pinky'); info=[]
    for p in parts:
        J=json.load(open(MH%p['src'])); fps=J['fps']; D=J['D']; t=r.t; sp=p.get('speed',1.); w0=np.ones(r.n)*p.get('w',1.); f0=np.ones(r.n)*p.get('fw',1.); src=p.get('s0',0.)+(t-(p['on'][0] if 'on' in p else 0.))*sp; end=(len(D['hand_l'])-1)/fps; src=np.clip(src,0,None); src=np.where(src>end,2*end-src,src).clip(0,end)
        for s in p.get('side','lr'):
            names=[b for b in r.ix if b.endswith('_'+s) and b in D and (b.startswith(A) or b.startswith(FN) )and 'twist' not in b and 'toe' not in b and 'corrective' not in b.lower()]
            for b in names:
                hand=b.startswith(FN); lag=0. if b.startswith(('clavicle','upperarm')) else .04 if b.startswith('lowerarm') else .09 if b.startswith('hand') else .13
                q=np.array(D[b])[:,3:]; x=np.clip(src,0,end)*fps; i=np.minimum(x.astype(int),len(q)-2); Q=slerp(q[i],q[i+1],x-i); w=f0 if hand else w0
                if b.startswith('clavicle'): w=w*clav*(1. if 'on' not in p else .5)
                if 'on' in p: w=w*ease(t-lag,*p['on'])*(1-ease(t-lag,*p['off']))
                r.Q[:,r.ix[b]]=slerp(r.Q[:,r.ix[b]],Q,w)
        info.append((p['src'],len(names)))
    print('REAL ARMS',info); return r
def realtalk(r,name,s0,speed=1.,on=None,off=None,rest=None,arm=1.,elbow=0.,sway=0.,armon=None,fwd=None,tmap=None,join=None):
    """arms, wrists and fingers from a recorded talk (BEAT, npz of beat.py): directions of each bone in the space of the chest, so the hands do what the hands of the real person did. on/off: seconds of the blend with the movement that r has already. elbow: degrees that bring the upper arms nearer to the trunk"""
    z=np.load('/path/to/mocap/beat_npz/%s.npz'%name); N=[str(x) for x in z['N']]; ix={n:i for i,n in enumerate(N)}; t=r.t; x=np.clip((s0+t*speed if tmap is None else __import__('scipy.interpolate',fromlist=['x']).PchipInterpolator(*zip(*tmap))(t))*float(z['fps']),0,len(z['P'])-2); a=x.astype(int); u=(x-a)[:,None]
    Pz,Rz=z['P'].astype(float),z['R'].astype(float); J=lambda n:Pz[a,ix[n]]*(1-u)+Pz[a+1,ix[n]]*u; I=np.array([0,0,0,1.])
    # chest frame of the recording: left, up of the trunk; ours: stance chest + its turn since the stance
    lf=J('LeftArm')-J('RightArm'); up=J('Neck')-J('Spine1'); fr3=lambda A,B:np.stack([unit(A),unit(B-unit(A)*(unit(A)*B).sum(1,keepdims=True)),np.cross(unit(A),unit(B-unit(A)*(unit(A)*B).sum(1,keepdims=True)))],-1)
    C=fr3(lf,up); P,G=r.fk(); i=r.ix; Ct=fr3(P[:,i['upperarm_l']]-P[:,i['upperarm_r']],P[:,i['neck_01']]-P[:,i['spine_02']])
    if fwd is not None:   # stooped person: both chest frames stand upright (heading only); fwd degrees bring the arms and hands to the front
        z_=np.broadcast_to([0,0,1.],(r.n,3)); fl=lambda v:unit(v*[1,1,0]); fu=lambda v:np.stack([fl(v),z_,np.cross(fl(v),z_)],-1); C=fu(lf); Ct=fu(P[:,i['upperarm_l']]-P[:,i['upperarm_r']]); g_=-np.radians(fwd(t) if callable(fwd) else np.full(r.n,float(fwd))); c_,s_=np.cos(g_),np.sin(g_); o_,e_=0*g_,0*g_+1; Ct=Ct@np.stack([np.stack([e_,o_,o_],-1),np.stack([o_,c_,s_],-1),np.stack([o_,-s_,c_],-1)],1)
    M=Ct@np.swapaxes(C,1,2); go=lambda v:np.einsum('nij,nj->ni',M,v); w=np.ones(r.n)
    if on: w=ease(t,*on)*(1-(ease(t,*off) if off else 0))
    wa=w*ease(t,*armon) if armon else w   # armon: the arms follow the recording only from this time; the wrists and fingers follow it always
    P0,G0=r.fk(f=0) if rest is None else rest.fk(f=0); P0,G0=P0[0],G0[0]
    arc=lambda a,b:qn(np.concatenate([np.cross(unit(a),unit(b)),1+(unit(a)*unit(b)).sum(-1,keepdims=True)],-1)); new={}
    for k,K in(('l','Left'),('r','Right')):
        ua,la,ha=(i[x_+k] for x_ in('upperarm_','lowerarm_','hand_')); S,E,H=(go(J(K+n)) for n in('Arm','ForeArm','Hand')); d1,d2=unit(E-S),unit(H-E)
        if elbow: sg=1 if k=='l' else -1; d1=unit(d1+np.tan(np.radians(elbow))*go(np.broadcast_to([0,0,0.],(r.n,3)))-np.tan(np.radians(elbow))*sg*Ct[:,:,0])
        if join: g2=np.radians(np.interp(t,*join['curve']) if isinstance(join,dict) else join[0]*ease(t,join[1],join[2]))*(1 if k=='l' else -1)*.5; yq=np.stack([0*g2,0*g2,np.sin(g2),np.cos(g2)],1); d2=qr(yq,d2); turn_=lambda v:qr(yq,v)   # join=(degrees,t0,t1): the forearms and hands turn inward until the fingers meet
        else: turn_=lambda v:v
        n1=np.cross(d1,d2); n0=np.cross(P0[la]-P0[ua],P0[ha]-P0[la]); FT=lambda A,B:np.stack([unit(A),unit(B-unit(A)*(unit(A)*B).sum(1,keepdims=True)),np.cross(unit(A),unit(B-unit(A)*(unit(A)*B).sum(1,keepdims=True)))],-1)
        gu=qm(mq_all(FT(d1,n1)@frame(P0[la]-P0[ua],n0).T),G0[ua]); gl=qm(mq_all(FT(d2,n1)@frame(P0[ha]-P0[la],n0).T),G0[la])
        f=go(J(K+'HandMiddle1')-J(K+'Hand')); sd=go(J(K+'HandPinky1')-J(K+'HandIndex1')); HF=FT(turn_(f),turn_(sd)); H0=handframe(P0,ha,i['index_01_'+k],i['middle_01_'+k],i['pinky_01_'+k]); hr=mq_all(HF@H0.T); gh=qm(hr,G0[ha]); new['upperarm_'+k]=gu; new['lowerarm_'+k]=gl; new['hand_'+k]=gh
        for fn in FI:
            m=f'{fn}_metacarpal_{k}'
            if m in i: new[m]=qm(hr,G0[i[m]])
            F_=fn.capitalize(); base=hr
            for a_ in range(3):
                b=i[f'{fn}_0{a_+1}_{k}']; q=J(f'{K}Hand{F_}{a_+2}')-J(f'{K}Hand{F_}{a_+1}'); q=turn_(go(q))
                v0=(P0[i[f'{fn}_0{a_+2}_{k}']]-P0[b]) if a_<2 else unit(qr(G0[b],qr(qi(G0[i[f'{fn}_02_{k}']]),P0[b]-P0[i[f'{fn}_02_{k}']])))
                if fn=='thumb':   # the root of the thumb differs from person to person: our relaxed thumb + the movement of the recording about its own middle pose
                    v=np.einsum('nji,nj->ni',HF,q); md=unit(np.median(unit(v),0)); q=np.einsum('nij,nj->ni',HF,qr(arc(np.broadcast_to(md,v.shape),unit(v)),np.broadcast_to(H0.T@unit(v0),v.shape)))
                base=qm(arc(qr(base,np.broadcast_to(v0,q.shape)),q),base); new[f'{fn}_0{a_+1}_{k}']=qm(base,G0[b])
    Q=r.Q.copy(); GG={}
    for j,p in enumerate(r.par):   # global -> local, from the trunk to the finger ends
        nm=r.N[j]; pg=GG[p] if p in GG else (G[:,p] if p>=0 else None)
        if nm in new: GG[j]=new[nm]; q=qn(qm(qi(pg),new[nm])); r.Q[:,j]=slerp(Q[:,j],q,wa if 'arm_' in nm else w)
        elif p in GG: GG[j]=qn(qm(pg,Q[:,j]))
    for f in range(1,r.n): r.Q[f]=np.where((r.Q[f]*r.Q[f-1]).sum(-1,keepdims=True)<0,-r.Q[f],r.Q[f])
    return r

def align(r,c,ref=0,trunk=1.,feet=1.):
    """own stance: the person takes the standing pose of the recording (its frame 0): direction of thighs, shins, feet, upper arms, forearms and the lean of the trunk. The MetaHuman idle (legs apart, elbows out) is not used any more"""
    P,G=r.fk(f=ref); P,G=P[0],G[0]; ix=r.ix; s,p0=c.ix,c.P0; z0=min(P[ix['ball_l']][2],P[ix['ball_r']][2]); arc=lambda a,b:qn(np.r_[np.cross(unit(a),unit(b)),1+unit(a)@unit(b)]); yaw=lambda a,b:qa((0,0,1.),np.degrees(np.arctan2(b[1],b[0])-np.arctan2(a[1],a[0])))
    mid=lambda X,a,b:(X[a]+X[b])/2; t0=mid(P,ix['upperarm_l'],ix['upperarm_r'])-mid(P,ix['thigh_l'],ix['thigh_r']); t1=mid(p0,s['L UpperArm'],s['R UpperArm'])-mid(p0,s['L Thigh'],s['R Thigh']); lean=slerp(np.array([0,0,0,1.]),arc(t0,t1),np.array(float(trunk))); T={'pelvis':lean}
    head={b:np.array([0,0,0,1.]) for b in('neck_01','neck_02','head')}; T.update(head)
    for k,K in(('l','L '),('r','R ')):
        for b,e,x,y in(('thigh_','calf_','Thigh','Calf'),('calf_','foot_','Calf','Foot'),('upperarm_','lowerarm_','UpperArm','Forearm'),('lowerarm_','hand_','Forearm','Hand')): T[b+k]=arc(P[ix[e+k]]-P[ix[b+k]],p0[s[K+y]]-p0[s[K+x]])
        T['foot_'+k]=slerp(np.array([0,0,0,1.]),yaw(P[ix['ball_'+k]]-P[ix['foot_'+k]],p0[s[K+'Toe0']]-p0[s[K+'Foot']]),np.array(float(feet))); T['hand_'+k]=T['lowerarm_'+k]
        T['thigh_'+k]=qm(T['thigh_'+k],qa((0,0,1.),0))
    Q=r.Q[ref].copy(); GG=np.zeros_like(Q)
    for i,p in enumerate(r.par):
        n=r.N[i]
        if n in T: GG[i]=qn(qm(T[n],G[i])); Q[i]=qn(qm(qi(GG[p]),GG[i])) if p>=0 else GG[i]
        else: GG[i]=Q[i] if p<0 else qn(qm(GG[p],Q[i]))
    r.Q[:]=Q; P1,_=r.fk(f=ref); dz=z0-min(P1[0][ix['ball_l']][2],P1[0][ix['ball_r']][2]); cx=(P1[0][ix['foot_l']]+P1[0][ix['foot_r']])/2-(P[ix['foot_l']]+P[ix['foot_r']])/2; d=np.array([-cx[0],-cx[1],dz]); L=qr(qi(G[ix['root']]) if 'root' in ix else np.array([0,0,0,1.]),d); i=ix['pelvis']; r.T[:]=r.T[ref]; r.T[:,i]+=L; r.off=r.off.copy(); r.off[i]=r.off[i]+L
    P1,_=r.fk(f=ref); P1=P1[0]; print('STANCE ankles apart %.1f toes out %s pelvis up %.1f elbow from middle %.1f'%(P1[ix['foot_l']][0]-P1[ix['foot_r']][0],[round(float(np.degrees(np.arctan2(sg*(P1[ix['ball_'+k]]-P1[ix['foot_'+k]])[0],(P1[ix['ball_'+k]]-P1[ix['foot_'+k]])[1])))) for k,sg in(('l',1),('r',-1))],dz,P1[ix['lowerarm_l']][0])); return r
