import sys,json,numpy as np; sys.path.insert(0,'.')
import retarget as X; from act import *; from hang import show
np.set_printoptions(precision=2,suppress=True)
for n,a in(('David','idle_33'),('Maria82','idle_28')):
    d=json.load(open(f'data/{n}_skel.json')); L={k:np.array(v,float) for k,v in d['loc'].items()}
    print(n,'loc len',len(L['hand_l']))
    r=Rig(f'data/{n}_skel.json',f'data/{a}.json'); i=r.ix
    for b in('lowerarm_l','hand_l','wrist_inner_l','wrist_outer_l','lowerarm_twist_01_l','lowerarm_twist_02_l','middle_metacarpal_l','thumb_01_l'):
        if b in i: print('%-22s ref'%b,L[b][:3],'anim',r.T[0,i[b]], 'anim rot vs ref', np.degrees(2*np.arccos(min(1,abs(np.dot(qn(L[b][3:7]),r.Q[0,i[b]]))))) if len(L[b])>=7 else '')
    # ref pose
    if len(L['hand_l'])>=7:
        Q0=r.Q.copy(); q=np.array([qn(L[b][3:7]) for b in r.N]); r2=Rig(f'data/{n}_skel.json',f'data/{a}.json'); r2.Q[:]=q; P,G=r2.fk(f=0); F=['thumb','index','middle','ring','pinky']
        show(n+' REF',P[0],lambda x,k:i[x+'_'+k],('upperarm','lowerarm','hand'),lambda j:[f'{F[j]}_0{a}' for a in(1,2,3)])
        P1,G1=r.fk(f=0); show(n+' IDLE',P1[0],lambda x,k:i[x+'_'+k],('upperarm','lowerarm','hand'),lambda j:[f'{F[j]}_0{a}' for a in(1,2,3)])
        X.relax(r)
        for nm,Q in(('idle',Q0),('relax',r.Q)):
            for k in 'lr':
                h=i['hand_'+k]; dq=qm(qi(q[h]),Q[0,h]) ; ax=unit(qr(qi(q[h]),L['hand_'+k][:3])); 
                sw,tw=X.swingtwist(dq[None],ax); s2=qr(dq,ax); print(nm,k,'hand local vs ref: twist',X.ang(tw), 'swing',X.ang(sw), 'forearm axis in hand space, change', s2-ax)
