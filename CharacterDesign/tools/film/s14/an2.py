import sys,json,numpy as np; sys.path.insert(0,'motion'); from act import *; import retarget as X
L=json.load(open('/tmp/s14/live1.json')); N=L['N']; ix={n:i for i,n in enumerate(N)}; S=json.load(open('motion/data/David_R2_skel.json')); par=dict(zip(S['N'],S['par']))
K=list(L['D']); V=np.array([L['D'][k] for k in K]); P=V[...,:3]
def rel(b): p=ix[par[b]]; return qm(qi(V[:,p,3:]),V[:,ix[b],3:])
print('time   | left: flex dev  twist-of-hand  elbow | right')
R=[]
for k,s in(('l',-1),('r',1)):
    w,e,i,m,p,u=(ix[x+k] for x in('hand_','lowerarm_','index_01_','middle_01_','pinky_01_','upperarm_')); a=unit(P[:,w]-P[:,e]); f=unit(P[:,m]-P[:,w]); sd=P[:,i]-P[:,p]; sd=unit(sd-f*(sd*f).sum(1,keepdims=True)); pn=np.cross(f,sd)*s
    fl=np.degrees(np.arctan2(-(a*pn).sum(1),(a*f).sum(1))); dv=np.degrees(np.arctan2(-(a*sd).sum(1),(a*f).sum(1)))
    d=qm(rel('hand_'+k),qi(np.array(S['loc']['hand_'+k][3:]))[None]); _,tw=X.swingtwist(d,unit(np.array(S['loc']['hand_'+k][:3]))); t=np.degrees(2*np.arctan2(tw[:,:3]@unit(np.array(S['loc']['hand_'+k][:3])),tw[:,3])); t=(t+180)%360-180
    el=np.degrees(np.arccos(np.clip((unit(P[:,e]-P[:,u])*a).sum(1),-1,1))); R.append((fl,dv,t,el))
for j,k in enumerate(K): print('%-7s'%k,' | '.join('%4.0f %4.0f %5.0f %4.0f'%tuple(x[j] for x in r) for r in R))
A=json.load(open('motion/data/idle_33.json'))['D']; print('bones whose length in Unreal differs from rest:')
for b in N[1:]:
    p=par[b]
    if p in ix:
        l=np.linalg.norm(P[0,ix[b]]-P[0,ix[p]]); r=np.linalg.norm(S['loc'][b][:3])
        if abs(l-r)>.6 and 'orrect' not in b and 'twist' not in b: print('  ',b,round(l,1),round(r,1),'file',np.round(np.linalg.norm(A[b][0][:3]),1) if b in A else '')
