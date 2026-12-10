import numpy as np, json
from lbs import *
from meas import M, frame, P, UP
N=json.load(open('../g/pred_v3g.json'))['names']
ARM={s:grp(['lowerarm','hand_'+s,'wrist','index_01_'+s,'index_02_'+s,'index_03_'+s,'middle_0','ring_0','pinky_0','thumb_0']) & np.array([d.endswith('_'+s) for d in dom]) for s in 'lr'}
UPA={s:np.array([d.startswith('upperarm') and d.endswith('_'+s) for d in dom]) for s in 'lr'}
TRK=grp(['spine','pelvis','clavicle'])
THI=grp(['thigh','pelvis'])
TG={s:np.array([d.startswith('thigh') and d.endswith('_'+s) for d in dom]) for s in 'lr'}
HANDG={s:np.array([(d.startswith(('hand_','index','middle','ring','pinky','thumb')) and d.endswith('_'+s)) for d in dom]) for s in 'lr'}
def mind(A,B):
    best=1e9
    for i in range(0,len(A),1500):
        d=np.sqrt(((A[i:i+1500,None,:]-B[None])**2).sum(-1)).min(); best=min(best,d)
    return best
def toloc(K):
    return {b:np.array(K[j],float) for j,b in enumerate(N)}
import meas as _m
REFL={n:np.array(v,float) for n,v in _m.X['refloc'].items()}
def ev(loc, full=True):
    L2=dict(REFL); L2.update(loc); cs=fk(L2); m=M(cs); f,l=frame(cs); S=skin(cs)
    fl,fr=P(cs,'foot_l'),P(cs,'foot_r'); m['ankle_sep']=np.linalg.norm((fl-fr)[:2])
    for s,sd in (('l',1),('r',-1)):
        g=P(cs,'ball_'+s)-P(cs,'foot_'+s); g[2]=0; g/=np.linalg.norm(g)
        m['toeout_'+s]=np.degrees(np.arctan2(sd*(g@l), g@f))
        m['armtrunk_'+s]=m['armtrunk_'+s]
        if full:
            sub=lambda msk,st=3: S[msk][::st]
            m['clr_forearm_'+s]=mind(sub(ARM[s],2),sub(TRK|THI,2))
            m['clr_upperarm_'+s]=mind(sub(UPA[s],2),sub(TRK,2))
            # hand lateral vs hip outline in front view, at hand z band
            H=S[HANDG[s]]; zlo,zhi=H[:,2].min(),H[:,2].max()
            body=S[(TRK|THI)&(S[:,2]>zlo)&(S[:,2]<zhi)]
            m['hand_lat_out_'+s]=(sd*(H@l)).max()-(sd*(body@l)).max() if len(body) else np.nan
            m['hand_fwd_vs_thigh_'+s]=(H@f).mean()-(S[TG[s]]@f)[(S[TG[s]][:,2]>zlo)&(S[TG[s]][:,2]<zhi)].mean()
    return m,cs,S
KEYS=['trunk','neckhead','seg_spine_04','seg_spine_05','seg_neck_01','seg_neck_02','seg_head','facepitch','knee_l','knee_r','ankle_sep','toeout_l','toeout_r','footz_l','footz_r','armtrunk_l','armtrunk_r','elbow_l','elbow_r','wristfwd_l','wristfwd_r','clr_forearm_l','clr_forearm_r','clr_upperarm_l','clr_upperarm_r','hand_lat_out_l','hand_lat_out_r','hand_fwd_vs_thigh_l','hand_fwd_vs_thigh_r']
