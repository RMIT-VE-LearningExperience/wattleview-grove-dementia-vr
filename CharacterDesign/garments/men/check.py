"""check.py: cloth through cloth in the arms-down pose: trouser points that stand outside of the top."""
import os,numpy as np; from tailor import *
H=os.path.dirname(os.path.abspath(__file__))
for w,t in(('david','Polo'),('enzo','Shirt')):
    b=Body(w); T,S=[np.load(f'{H}/work/{w.capitalize()}_{n}.npz') for n in('Trousers',t)]; p,q=b.skin(T['R'],T['W'],1.),b.skin(S['R'],S['W'],1.); F=tris(S['F']); F=F[(S['part']=='cloth')[F].all(1)]; hem=np.median(q[S['part']=='hem'][:,2]); p=p[p[:,2]>hem+.02]
    _,_,f,_,sd=nearest(p,q,F,None,.04); m=(f>=0)&(sd>0); print('Q',w,'trouser points under the top',len(p),'outside it',int(m.sum()),'worst mm',round(float(sd[m].max())*1000,1) if m.any() else 0)
