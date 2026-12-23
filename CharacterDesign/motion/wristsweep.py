"""wristsweep.py NAME "[(flex,dev,palm),...]" : take TestW, one hand position for each 0.5 s (None = the MetaHuman idle) ; pictures with tb.sh NAME TestW"""
import sys; sys.path.insert(0,'.')
import retarget as X,numpy as np; from act import *; from face import mix,load
D='data/'; n=sys.argv[1]; V=eval(sys.argv[2]); ST=dict(David='idle_33',Enzo='idle_21',Gardener='idle_28',Maria82='idle_28'); mk=lambda:Rig(D+n+'_skel.json',D+ST[n]+'.json')
r=mk(); out=r.Q.copy(); base=r.Q[:1].copy()
for j,v in enumerate(V):
    q=mk(); q.Q[:]=base; q.T[:]=q.T[:1]
    if v is not None: X.relax(q,flex=(v[0],)*2,dev=(v[1],)*2,palm=(v[2],)*2,**(v[3] if len(v)>3 else {}))
    out[j*15:(j+1)*15]=q.Q[0]
r.Q=out; r.T[:]=r.T[:1]; m=15*len(V); r.Q=r.Q[:m]; r.T=r.T[:m]; r.n=m; r.t=np.arange(m)/r.fps; r.save(D+'take_TestW.json',mix(load(D+'idle_face.json'),21+r.t,load(D+'happy.json'),.1*np.ones(r.n)))
