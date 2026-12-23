import json,numpy as np,sys; sys.path.insert(0,'motion'); from act import *
np.set_printoptions(precision=2,suppress=True)
R=json.load(open('/tmp/star3/ref_m.json')); L=json.load(open('/tmp/star3/lv.json')); S=json.load(open('motion/data/David_skel.json')); par=dict(zip(S['N'],S['par'])); ix={n:i for i,n in enumerate(L['N'])}; D=np.array(L['D']['t'])
T=json.load(open('motion/data/take_TestD.json'))['bones']
def loc(n):
    a,p=D[ix[n]],D[ix[par[n]]]; return np.r_[qr(qi(p[3:]),a[:3]-p[:3]),qn(qm(qi(p[3:]),a[3:]))]
ang=lambda a,b:np.degrees(2*np.arccos(min(1,abs(np.dot(qn(a),qn(b))))))
rows=[]
for n in S['N']:
    if n not in R or par[n] not in ix: continue
    r=np.array(R[n]); l=loc(n); t=np.array(T[n][0]) if n in T else r; rows.append((np.linalg.norm(l[:3]-r[:3]),n,r[:3],l[:3],t[:3],ang(r[3:],l[3:]),ang(r[3:],t[3:])))
for x in sorted(rows,key=lambda x:-x[0])[:45]: print('%.2f %-28s bind'%x[:2],x[2],'live',x[3],'track',x[4],'rot live %.0f track %.0f'%x[5:])
print()
for n in('hand_l','wrist_inner_l','wrist_outer_l','lowerarm_twist_01_l','lowerarm_twist_02_l','lowerarm_l','upperarm_l'):
    for x in rows:
        if x[1]==n: print('%.2f %-28s bind'%x[:2],x[2],'live',x[3],'track',x[4],'rot live %.0f track %.0f'%x[5:])
