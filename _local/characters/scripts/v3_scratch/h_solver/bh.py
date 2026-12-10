from solve_h import *
from meas import sag
CHILD={'spine_03':'spine_04','spine_04':'spine_05','spine_05':'neck_01','neck_01':'neck_02','neck_02':'head'}
def set_seg(loc,cs,b,target,f,l):
    c=CHILD[b]
    for _ in range(4):
        cur=sag(P(cs,c)-P(cs,b),f); d=target-cur
        if abs(d)<0.02: break
        rotsub(loc,cs,b,FLEX(l,d)); cs2=fk(loc)
        new=sag(P(cs2,c)-P(cs2,b),f)
        if abs(target-new)>abs(d):  # wrong sign
            rotsub(loc,cs2,b,FLEX(l,-2*d)); cs2=fk(loc)
        cs=cs2
    return cs
def leg_ik(loc,cs,s,T):
    H=P(cs,'thigh_'+s); K0=P(cs,'calf_'+s)
    a=np.linalg.norm(K0-H); bb=np.linalg.norm(P(cs,'foot_'+s)-K0)
    dv=T-H; d=np.linalg.norm(dv); u=dv/d
    if d>a+bb: d=a+bb-1e-6
    v=(K0-H)-((K0-H)@u)*u; v/=np.linalg.norm(v)
    ca=(a*a+d*d-bb*bb)/(2*a*d); sa=np.sqrt(max(1-ca*ca,0))
    K=H+u*a*ca+v*a*sa
    rotsub(loc,cs,'thigh_'+s,rot_between(K0-H,K-H)); cs=fk(loc)
    rotsub(loc,cs,'calf_'+s,rot_between(P(cs,'foot_'+s)-P(cs,'calf_'+s),T-P(cs,'calf_'+s))); cs=fk(loc)
    return cs
def set_world_rot(loc,cs,b,qw):
    rotsub(loc,cs,b,qmul(qw,qinv(cs[b][1]))); return fk(loc)
def build(p):
    loc=locf(REF); cs=fk(loc); f,l=frame(cs)
    for b in ('spine_01','spine_02','spine_03'):
        rotsub(loc,cs,b,FLEX(l,p['lo'])); cs=fk(loc)
    for b in ('spine_04','spine_05','neck_01','neck_02'):
        cs=set_seg(loc,cs,b,p['seg'][b],f,l)
    fa=meas.FS*qrot(cs['head'][1],np.eye(3)[meas.FI])
    rotsub(loc,cs,'head',rot_between(fa,f)); cs=fk(loc)
    if p.get('level',True):
        hd=P(cs,'thigh_l')-P(cs,'thigh_r'); ang=np.degrees(np.arctan2(hd[2],hd@l))
        R=aa(f,ang); q1=cs['spine_01'][1]
        rotsub(loc,cs,'pelvis',R); cs=fk(loc)
        cs=set_world_rot(loc,cs,'spine_01',q1)
    # stance: feet at hip-mid +- half sep along l, forward = mean source foot fwd
    hip=(P(cs,'thigh_l')+P(cs,'thigh_r'))/2
    ffw=np.mean([(P(cs,'foot_'+s)-hip)@f for s in 'lr'])+p.get('ffw',0)
    T={}
    for s,sd in (('l',1),('r',-1)):
        t=hip+f*ffw+sd*l*p['sep']/2; t[2]=p['zf']; T[s]=t
    dzs=[]
    for s in 'lr':
        H=P(cs,'thigh_'+s); K=P(cs,'calf_'+s); Ft=P(cs,'foot_'+s)
        a=np.linalg.norm(K-H); bb=np.linalg.norm(Ft-K); k=np.radians(p['knee'])
        d=np.sqrt(a*a+bb*bb+2*a*bb*np.cos(k))
        hz=T[s][2]+np.sqrt(max(d*d-((H[:2]-T[s][:2])**2).sum(),0)); dzs.append(hz-H[2])
    dz=np.mean(dzs)
    rq=cs['root'][1]; tl=qrot(qinv(rq),np.array([0,0,dz]))
    loc['pelvis'][:3]+=tl; cs=fk(loc)
    FQ={}
    for s,sd in (('l',1),('r',-1)):
        cs=leg_ik(loc,cs,s,T[s])
        gt=f*np.cos(np.radians(p['toe']))+sd*l*np.sin(np.radians(p['toe']))
        gR=P(RC,'ball_'+s)-P(RC,'foot_'+s)
        yaw=np.degrees(np.arctan2(gt[1],gt[0])-np.arctan2(gR[1],gR[0]))
        for fb in ('foot_'+s,'ball_'+s):
            D=qmul(aa(UP,yaw),RC[fb][1]); cs=set_world_rot(loc,cs,fb,D); FQ[fb]=D
    f,l=frame(cs)
    for s,sd in (('l',1),('r',-1)):
        U=P(cs,'upperarm_'+s); E=P(cs,'lowerarm_'+s)
        tgt=-UP*np.cos(np.radians(p.get('abd_'+s,p['abd'])))+sd*l*np.sin(np.radians(p.get('abd_'+s,p['abd'])))
        tgt=nq(np.array(qrot(aa(-l,p['aflex']),tgt)))
        rotsub(loc,cs,'upperarm_'+s,rot_between(E-U,tgt)); cs=fk(loc)
        U,E,Hh=P(cs,'upperarm_'+s),P(cs,'lowerarm_'+s),P(cs,'hand_'+s)
        ua=E-U; fo=Hh-E; cur=np.degrees(np.arccos(np.clip(nq(ua)@nq(fo),-1,1)))
        hinge=nq(np.cross(ua,fo))
        rotsub(loc,cs,'lowerarm_'+s,aa(hinge,p['elb']-cur)); cs=fk(loc)
        if p.get('carry',0):
            fo=nq(P(cs,'hand_'+s)-P(cs,'lowerarm_'+s)); tg=nq(fo+sd*l*np.tan(np.radians(p['carry'])))
            rotsub(loc,cs,'lowerarm_'+s,rot_between(fo,tg)); cs=fk(loc)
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
        d_h=nq(Pp('middle_01')-Pp('hand')); rad=Pp('index_01')-Pp('pinky_01'); rad=nq(rad-(rad@d_h)*d_h)
        palm=np.cross(d_h,rad) if s=='r' else np.cross(rad,d_h)
        for fn,degs in CUR.items():
            for i,deg in zip((1,2,3),degs):
                b='%s_%02d_%s'%(fn,i,s)
                nx='%s_%02d_%s'%(fn,i+1,s) if i<3 else None
                dd=nq(P(cs,nx)-P(cs,b)) if nx else nq(P(cs,b)-P(cs,'%s_%02d_%s'%(fn,i-1,s)))
                rotsub(loc,cs,b,aa(np.cross(dd,palm),deg)); cs=fk(loc)
    TW={s:T[s]-hip for s in 'lr'}
    return loc,tl,cs,{'T':T,'FQ':FQ}
