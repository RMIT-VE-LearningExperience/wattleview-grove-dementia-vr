import json,sys,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; sys.path.insert(0,'motion'); from act import unit
f,ax=plt.subplots(1,4,figsize=(16,7))
for p,c in((sys.argv[1],'r'),(sys.argv[2],'b')):
    D=json.load(open(p)); V=np.array(D['Body']); B={n:np.array(v[:3]) for n,v in D['bones'].items()}
    for j,k in enumerate('lr'):
        e,h=B['lowerarm_'+k],B['hand_'+k]; a=unit(h-e); r=B['index_01_'+k]-B['pinky_01_'+k]; r=unit(r-a*(r@a)); d=np.cross(a,r); q=V-h; s=q@a; m=(np.linalg.norm(q,axis=1)<20)
        for i,w in enumerate((d,r)):
            S=np.arange(-14,16,.4); L=[(q[m&(abs(s-t)<.4)]@w) for t in S]; g=ax[j*2+i]; g.plot([l.min() if len(l) else np.nan for l in L],-S,c); g.plot([l.max() if len(l) else np.nan for l in L],-S,c); g.set_aspect('equal'); g.set_title(k+(' edge view' if i==0 else ' back view')); g.grid()
plt.savefig(sys.argv[3],dpi=60)
