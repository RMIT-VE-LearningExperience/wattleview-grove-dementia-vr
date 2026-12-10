from fk import *
UP=np.array([0,0,1.])
def frame(cs):
    l=cs['thigh_l'][0]-cs['thigh_r'][0]; l[2]=0; l/=np.linalg.norm(l)
    f=np.cross(UP,l); return f,l
def sag(v,f): return np.degrees(np.arctan2(v@f, v@UP))
def ang(a,b): a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); return np.degrees(np.arccos(np.clip(a@b,-1,1)))
P=lambda cs,n: cs[n][0]
def refcs():
    return fk({n:np.array(v) for n,v in X['refloc'].items()})
RC=refcs()
# face axes from ref pose: head axis most forward / most up
def axes(q): return [qrot(q,e) for e in np.eye(3)]
ra=axes(RC['head'][1]); FI=int(np.argmax([abs(a[1]) for a in ra])); FS=np.sign(ra[FI][1]); UI=int(np.argmax([abs(a[2]) for a in ra])); US=np.sign(ra[UI][2])
def M(cs):
    f,l=frame(cs); o={}
    o['bodyyaw']=np.degrees(np.arctan2(f[0],f[1]))
    o['trunk']=sag(P(cs,'neck_01')-P(cs,'pelvis'),f)
    o['lowsp']=sag(P(cs,'spine_03')-P(cs,'pelvis'),f)
    o['upsp']=sag(P(cs,'neck_01')-P(cs,'spine_03'),f)
    for a,b in (('pelvis','spine_01'),('spine_01','spine_02'),('spine_02','spine_03'),('spine_03','spine_04'),('spine_04','spine_05'),('spine_05','neck_01'),('neck_01','neck_02'),('neck_02','head')):
        o['seg_'+b]=sag(P(cs,b)-P(cs,a),f)
    o['neckhead']=sag(P(cs,'head')-P(cs,'neck_01'),f)
    fa=FS*qrot(cs['head'][1],np.eye(3)[FI]); o['facepitch']=np.degrees(np.arcsin(-fa[2]))  # + = face down
    o['faceyaw']=np.degrees(np.arctan2(fa@l, fa@f))  # + = to her left
    hip=(P(cs,'thigh_l')+P(cs,'thigh_r'))/2
    o['bottom']=(P(cs,'pelvis')-hip)@f
    for s,sd in (('l',1),('r',-1)):
        th,ca,ft,ba=P(cs,'thigh_'+s),P(cs,'calf_'+s),P(cs,'foot_'+s),P(cs,'ball_'+s)
        o['knee_'+s]=ang(ca-th,ft-ca)
        o['footz_'+s]=ft[2]; o['ballz_'+s]=ba[2]
        fx=ba-ft; o['footpitch_'+s]=np.degrees(np.arctan2(fx[2],np.linalg.norm(fx[:2])))
        ua=P(cs,'lowerarm_'+s)-P(cs,'upperarm_'+s); fo=P(cs,'hand_'+s)-P(cs,'lowerarm_'+s)
        tr=P(cs,'neck_01')-P(cs,'pelvis')
        o['armtrunk_'+s]=ang(ua,-tr); o['armflex_'+s]=np.degrees(np.arctan2(ua@f,-ua[2])); o['armabd_'+s]=np.degrees(np.arctan2(sd*(ua@l),-ua[2]))
        o['elbow_'+s]=ang(ua,fo)
        o['wristfwd_'+s]=(P(cs,'hand_'+s)-hip)@f
        o['clavfwd_'+s]=(P(cs,'upperarm_'+s)-P(cs,'clavicle_'+s))@f
        o['clavz_'+s]=(P(cs,'upperarm_'+s)-P(cs,'clavicle_'+s))[2]
    o['headz']=P(cs,'head')[2]
    return o
def show(name,ms):
    ks=list(ms[0].keys())
    print('==',name)
    for k in ks:
        v=np.array([m[k] for m in ms]); print('%-14s mean %7.2f  min %7.2f max %7.2f'%(k,v.mean(),v.min(),v.max()))
if __name__=='__main__':
    TS=[0.0,2.0,5.0,6.0,9.0,11.0,12.0]
    print('ref', {k:round(v,2) for k,v in M(RC).items()})
    for an in ('RT_AS_RelaxedIdle_R3','RT_AS_RelaxedIdle_R3_v3f'):
        show(an,[M(fk(local(an,t))) for t in TS])
