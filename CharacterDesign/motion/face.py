"""face.py (plain Python): face curves = MetaHuman's idle face (blinks, eye life) + a part of a smile + eye and lid changes."""
import json,numpy as np
def load(p): return json.load(open(p))['D']
def sample(D,t): return {n:np.interp(t,v[0],v[1]) if v[0] else np.zeros(len(t)) for n,v in D.items()}
def mix(idle,t,smile=None,w=None,k=1.,extra=None,calm=1.):
    C={n:(v if any(x in n.lower() for x in('look','blink','eye','pupil')) else v*calm) for n,v in sample(idle,t).items()}   # calm < 1: less of the idle's own mouth and brow movement
    if smile:
        S={n:(v[1][len(v[1])//2] if v[1] else 0.) for n,v in smile.items()}
        for n,v in S.items():
            if abs(v)>1e-4 and not any(x in n.lower() for x in('look','blink','head','neck','jawopen','teeth','tongue')): C[n]=C.get(n,np.zeros(len(t)))+(v-0*C.get(n,0))*w*k
    for n,v in (extra or {}).items(): C[n]=C.get(n,np.zeros(len(t)))+v
    return {n:np.round(np.clip(v,-1,1),5).tolist() for n,v in C.items()}
