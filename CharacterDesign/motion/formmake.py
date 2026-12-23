"""formmake.py NAME BIND.json REF.json : BIND = body points in the bind pose, REF = local reference joints -> motion/forms/NAME.json (points to move)"""
import json,sys,numpy as np; sys.path.insert(0,'motion'); from act import *; from wristform import form
n,b,rf=sys.argv[1:4]; keep=float(sys.argv[4]) if len(sys.argv)>4 else .1; R=json.load(open(rf)); S=json.load(open(f'motion/data/{n}_skel.json')); par=dict(zip(S['N'],S['par'])); G={}
def g(k):
    if k not in G:
        l=np.array(R[k]); p=par.get(k); G[k]=l if p not in R else np.r_[g(p)[:3]+qr(g(p)[3:],l[:3]),qn(qm(g(p)[3:],qn(l[3:])))]
    return G[k]
D=dict(Body=json.load(open(b))['V'],bones={k:g(k).tolist() for k in R}); json.dump(D,open(f'/tmp/star3/bind_{n}.json','w')); a=np.array(D['Body']); O=form(D,keep); m=np.linalg.norm(O-a,axis=1)>.003
D['Body']=O.tolist(); json.dump(D,open(f'/tmp/star3/wf_{n}.json','w')); json.dump(dict(move=[[p,q] for p,q in zip(a[m].round(4).tolist(),O[m].round(4).tolist())]),open(f'motion/forms/{n}.json','w')); print('FORM FILE',n,m.sum(),'points, largest move %.2f cm'%np.linalg.norm(O-a,axis=1).max())
