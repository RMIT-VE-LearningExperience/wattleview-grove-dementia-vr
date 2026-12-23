"""poke.py: neck skin against the clothes in real poses. under = cloth lies over the skin; over = skin lies over the cloth (fault). numpy only."""
import json,numpy as np,sys; sys.path.insert(0,'motion'); from act import *
def lbs(w,jt):
    V=np.array(w['V']); nm=[b[1] for b in w['B']]; R=np.array([b[2] for b in w['B']]); J=np.array([jt[n] for n in nm]); O=np.zeros_like(V); s=np.zeros(len(V))
    I=[(v,b,x) for v,l in enumerate(w['W']) for b,x in l]; v,b,x=(np.array(k) for k in zip(*I)); q=qn(qm(J[b,3:],qi(R[b,3:]))); p=J[b,:3]+qr(q,V[v]-R[b,:3]); np.add.at(O,v,p*x[:,None]); np.add.at(s,v,x); O[s>0]/=s[s>0][:,None]; return O,s>0
def rays(o,d,A,B,C,mx):
    """distance to the nearest triangle on each ray, inf = none"""
    out=np.full(len(o),np.inf); mid=(A+B+C)/3; rad=np.linalg.norm(A-mid,axis=1).max()+mx; e1,e2=B-A,C-A
    for i in range(len(o)):
        k=np.nonzero(np.linalg.norm(mid-o[i],axis=1)<rad)[0]
        if not len(k): continue
        h=np.cross(d[i],e2[k]); a=(e1[k]*h).sum(1); a=np.where(abs(a)<1e-9,1e-9,a); s=o[i]-A[k]; u=(s*h).sum(1)/a; q=np.cross(s,e1[k]); v=(q@d[i])/a; t=(e2[k]*q).sum(1)/a; m=(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<mx)
        if m.any(): out[i]=t[m].min()
    return out
def normals(V,T):
    n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N=np.zeros_like(V); [np.add.at(N,T[:,j],n) for j in range(3)]; return unit(N+1e-12)
def state(po,w,sel=None,part='Face'):
    D=json.load(open(po)); jt=json.load(open(po+'.j')); F=np.array(D[part]['V']); T=np.array(D[part]['T']); C,ok=lbs(w,jt); CT=np.array(w['T']); CT=CT[ok[CT].all(1)]; N=normals(F,T)
    if (N*(F-F.mean(0))).sum()<0: N=-N
    if sel is None: cz=C[ok]; sel=np.nonzero((F[:,2]>C[ok][:,2].max()-22)&(F[:,2]<C[ok][:,2].max()+1)&(np.hypot(F[:,0]-F[:,0].mean(),F[:,1]-F[:,1].mean())<18))[0]
    A,B,CC=C[CT[:,0]],C[CT[:,1]],C[CT[:,2]]; o=F[sel]; n=N[sel]; return sel,rays(o,n,A,B,CC,3.5),rays(o+n*.01,-n,A,B,CC,2.5),F,C,T,CT
