import sys,json,numpy as np; sys.path.insert(0,'motion'); from act import *; import retarget as X
L=json.load(open(sys.argv[1])); S=json.load(open('motion/data/David_R2_skel.json')); print(list(L)[:20])
N=S['N']; ix={n:i for i,n in enumerate(N)}; par=dict(zip(N,S['par']))
def loc(v,b):
    v=np.array(v); p=v[ix[par[b]]]; c=v[ix[b]]; return qr(qi(p[3:]),c[:3]-p[:3]),qm(qi(p[3:]),c[3:])
for key,v in L.items():
    if key in('N','bones'): continue
    print('==',key)
    for b in('upperarm_l','lowerarm_l','hand_l','lowerarm_r','hand_r','middle_01_l','calf_l','foot_l','spine_05','head'):
        l,_=loc(v,b); r=np.array(S['loc'][b][:3]); print('  %-14s engine %.2f  rest %.2f'%(b,np.linalg.norm(l),np.linalg.norm(r)))
    for k in 'lr':
        for b in('upperarm_twist_01_','upperarm_twist_02_','lowerarm_twist_02_','lowerarm_twist_01_','hand_','wrist_inner_','wrist_outer_'):
            l,q=loc(v,b+k); q0=np.array(S['loc'][b+k][3:]); d=qm(q,qi(q0)); ax=unit(np.array(S['loc'][('hand_' if 'lower' in b or 'wrist' in b or b=='hand_' else 'lowerarm_')+k][:3])); _,tw=X.swingtwist(d,ax); t=np.degrees(2*np.arctan2(tw[:3]@ax,tw[3])); t=(t+180)%360-180
            print('  %-20s total turn %.0f  twist about the arm %.0f  moved %.2f'%(b+k,X.ang(d),t,np.linalg.norm(l-np.array(S['loc'][b+k][:3]))))
