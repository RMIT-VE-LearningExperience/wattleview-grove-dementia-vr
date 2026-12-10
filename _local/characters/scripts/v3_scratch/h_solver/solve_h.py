import json, numpy as np, sys
from fk import qmul,qinv,qrot,aa,fk,PAR
import meas
from meas import M, RC, P, frame, UP
S=json.load(open('../g/src_all.json')); N=S['names']; F=np.array(S['frames']); L=S['len']
TFIX={k:np.array(v) for k,v in json.load(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/tfix_R3.json')).items()}
REFL={n:np.array(v) for n,v in meas.X['refloc'].items()}
def locf(i):
    # LIVE model: non-pelvis translations = mesh ref; pelvis = readback - tfix (verified 1 mm on f150 v3f)
    o={}
    for j,b in enumerate(N):
        v=F[i,j].copy()
        if b=='pelvis': v[:3]=v[:3]-TFIX['pelvis']
        elif b in REFL and b!='root': v[:3]=REFL[b][:3]
        o[b]=v
    return o
def nq(q): return q/np.linalg.norm(q)
def rot_between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=np.cross(a,b); s=np.linalg.norm(c); d=a@b
    if s<1e-9: return np.array([0,0,0,1.])
    return aa(c, np.degrees(np.arctan2(s,d)))
def rotsub(loc,cs,b,R):
    p=PAR[b]; pq=cs[p][1]
    loc[b][3:7]=nq(qmul(qinv(pq),qmul(R,cs[b][1])))
REF=150
FLEX=lambda l,deg: aa(-l,deg)
CUR={"index":(5,7,2),"middle":(9,13,7),"ring":(11,15,7),"pinky":(13,17,7)}
def build(p, verbose=False):
    """p: dict of params. returns (loc_new_ref, tadd_pelvis_local, report)"""
    loc=locf(REF); cs=fk(loc); f,l=frame(cs)
    # A spine
    for b,deg in (('spine_01',p['lo']),('spine_02',p['lo']),('spine_03',p['lo']),('spine_04',p['up']),('spine_05',p['up'])):
        rotsub(loc,cs,b,FLEX(l,deg)); cs=fk(loc)
    # B neck
    for b in ('neck_01','neck_02'):
        rotsub(loc,cs,b,FLEX(l,p['nk'])); cs=fk(loc)
    # C head: face axis -> horizontal forward (f), keep minimal
    fa=meas.FS*qrot(cs['head'][1],np.eye(3)[meas.FI])
    rotsub(loc,cs,'head',rot_between(fa,f)); cs=fk(loc)
    # D pelvis height + leg IK
    ZF=p['zf']; legs={}
    for s in 'lr':
        H=P(cs,'thigh_'+s); K=P(cs,'calf_'+s); Ft=P(cs,'foot_'+s)
        a=np.linalg.norm(K-H); bb=np.linalg.norm(Ft-K); k=np.radians(p['knee'])
        d=np.sqrt(a*a+bb*bb+2*a*bb*np.cos(k))
        T=np.array([Ft[0],Ft[1],ZF]); hz=T[2]+np.sqrt(max(d*d-((H[:2]-T[:2])**2).sum(),0))
        legs[s]=(T,hz-H[2],d)
    dz=np.mean([legs[s][1] for s in 'lr'])
    if p.get('eq'):
        for s in 'lr':
            T,_,d=legs[s]; H=P(cs,'thigh_'+s)+np.array([0,0,dz]); hv=T[:2]-H[:2]; r0=np.linalg.norm(hv)
            r=np.sqrt(max(d*d-(H[2]-T[2])**2,0)); T2=T.copy(); T2[:2]=H[:2]+hv/r0*r
            legs[s]=(T2,legs[s][1],d,np.linalg.norm(T2-T))
    rq=cs['root'][1]; tl=qrot(qinv(rq),np.array([0,0,dz]))
    loc['pelvis'][:3]+=tl; cs=fk(loc)
    for s in 'lr':
        T=legs[s][0]; H=P(cs,'thigh_'+s); K0=P(cs,'calf_'+s)
        a=np.linalg.norm(K0-H); bb=np.linalg.norm(P(cs,'foot_'+s)-K0)
        dv=T-H; d=np.linalg.norm(dv); u=dv/d
        if d>a+bb: d=a+bb-1e-6
        v=(K0-H)-((K0-H)@u)*u; v/=np.linalg.norm(v)
        ca=(a*a+d*d-bb*bb)/(2*a*d); sa=np.sqrt(max(1-ca*ca,0))
        K=H+u*a*ca+v*a*sa
        rotsub(loc,cs,'thigh_'+s,rot_between(K0-H,K-H)); cs=fk(loc)
        rotsub(loc,cs,'calf_'+s,rot_between(P(cs,'foot_'+s)-P(cs,'calf_'+s),T-P(cs,'calf_'+s))); cs=fk(loc)
        for fb in ('foot_'+s,'ball_'+s):
            gR=P(RC,'ball_'+s)-P(RC,'foot_'+s); g=P(cs,'ball_'+s)-P(cs,'foot_'+s)
            yaw=np.degrees(np.arctan2(g[1],g[0])-np.arctan2(gR[1],gR[0]))
            D=qmul(aa(UP,yaw),RC[fb][1])
            rotsub(loc,cs,fb,qmul(D,qinv(cs[fb][1]))); cs=fk(loc)
    # E arms
    f,l=frame(cs)
    for s,sd in (('l',1),('r',-1)):
        U=P(cs,'upperarm_'+s); E=P(cs,'lowerarm_'+s)
        tgt=-UP*np.cos(np.radians(p['abd']))+sd*l*np.sin(np.radians(p['abd']))
        tgt=nq(np.array(qrot(aa(-l,p['aflex_'+s]),tgt)))
        rotsub(loc,cs,'upperarm_'+s,rot_between(E-U,tgt)); cs=fk(loc)
        U,E,Hh=P(cs,'upperarm_'+s),P(cs,'lowerarm_'+s),P(cs,'hand_'+s)
        ua=E-U; fo=Hh-E; cur=np.degrees(np.arccos(np.clip(nq(ua)@nq(fo),-1,1)))
        hinge=nq(np.cross(ua,fo))
        rotsub(loc,cs,'lowerarm_'+s,aa(hinge,p['elb_'+s]-cur)); cs=fk(loc)
        # wrist straight + palm medial
        Pp=lambda b: P(cs,b+'_'+s)
        d_f=nq(Pp('hand')-Pp('lowerarm')); d_h=nq(Pp('middle_01')-Pp('hand'))
        rad=Pp('index_01')-Pp('pinky_01'); rad=nq(rad-(rad@d_h)*d_h)
        palm=np.cross(d_h,rad) if s=='r' else np.cross(rad,d_h)
        Ww=rot_between(d_h,d_f); palm2=qrot(Ww,palm)
        want=-sd*l
        pp=nq(palm2-(palm2@d_f)*d_f); ww=nq(want-(want@d_f)*d_f)
        tw=np.degrees(np.arctan2(np.cross(pp,ww)@d_f, pp@ww))*p['twk']
        rotsub(loc,cs,'lowerarm_'+s,aa(d_f,tw)); cs=fk(loc)
        Hd=nq(Pp('middle_01')-Pp('hand')); rotsub(loc,cs,'hand_'+s,rot_between(Hd,nq(Pp('hand')-Pp('lowerarm')))); cs=fk(loc)
        # fingers
        d_h=nq(Pp('middle_01')-Pp('hand')); rad=Pp('index_01')-Pp('pinky_01'); rad=nq(rad-(rad@d_h)*d_h)
        palm=np.cross(d_h,rad) if s=='r' else np.cross(rad,d_h)
        for fn,degs in CUR.items():
            for i,deg in zip((1,2,3),degs):
                b='%s_%02d_%s'%(fn,i,s)
                nx='%s_%02d_%s'%(fn,i+1,s) if i<3 else None
                dd=nq(P(cs,nx)-P(cs,b)) if nx else nq(P(cs,b)-P(cs,'%s_%02d_%s'%(fn,i-1,s)))
                rotsub(loc,cs,b,aa(np.cross(dd,palm),deg)); cs=fk(loc)
    return loc,tl,cs,{s:legs[s][3:] for s in legs}
