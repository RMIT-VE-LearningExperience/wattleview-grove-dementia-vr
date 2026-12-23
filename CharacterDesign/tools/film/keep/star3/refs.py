import json,numpy as np,sys; sys.path.insert(0,'motion'); from act import *
R=json.load(open('/tmp/star3/ref_m.json')); S=json.load(open('motion/data/David_skel.json')); par=dict(zip(S['N'],S['par'])); G={}
def g(n):
    if n not in G:
        l=np.array(R[n]); p=par.get(n)
        G[n]=l if p not in R else np.r_[g(p)[:3]+qr(g(p)[3:],l[:3]),qn(qm(g(p)[3:],qn(l[3:])))]
    return G[n]
C=json.load(open('/tmp/star3/cfm_David.json')); json.dump(dict(Body=C['V'],bones={n:g(n).tolist() for n in R}),open('/tmp/star3/bind_David.json','w')); V=np.array(C['V']); print(V.min(0),V.max(0),g('hand_l')[:3],g('head')[:3])
