import sys; sys.path[:0]=['garments','motion']
import numpy as np, posedrape as pd; from scipy.sparse import csr_matrix
D=np.load('Saved/star15/drape/david.npz',allow_pickle=True); S=np.load('Saved/star17/pd34.npz',allow_pickle=True); sk=pd.Skel('david','David_R2_skel',132*30//24+18,quiet=True); p=pd.Part(D,'David_Polo',sk); w=S['David_Polo.w8']; B=S['David_Polo.b8']; G=p.V
u,c=np.unique(p.isl,return_counts=True); body=p.isl==u[c.argmax()]
P=p.pose(sk.mats(1.),S['David_Polo.V']*pd.MY)
k=np.nonzero(body&(np.abs(G[:,0])>.10)&(np.abs(G[:,0])<.2)&(G[:,2]>1.36)&(G[:,2]<1.5)&(G[:,1]>0))[0]
F=p.F[body[p.F].all(1)]; import collections; nb=collections.defaultdict(set)
for a,b_,c_ in F:
    for i,j in((a,b_),(b_,c_),(c_,a)): nb[i].add(j); nb[j].add(i)
V=S['David_Polo.V']*pd.MY; r=[]
for i in k:
    j=list(nb[i]); el=np.linalg.norm(P[j]-P[i],axis=1).mean(); W=lambda q:{str(b):x for b,x in zip(B[q],w[q]) if x>.02}; a=W(i); dm=np.mean([sum(abs(a.get(t,0)-W(q).get(t,0)) for t in set(a)|set(W(q))) for q in j]); r.append((np.linalg.norm(P[j].mean(0)-P[i])/el,dm,el,i))
r=np.array(r); print('edge mm',np.percentile(r[:,2],[5,50,95])*1000,'bend',np.percentile(r[:,0],[50,95,100]).round(3),'weight step',np.percentile(r[:,1],[50,95,100]).round(2))
for q in r[np.argsort(-r[:,0])][:14]: i=int(q[3]); print(G[i].round(3),'bend %.2f dw %.2f'%(q[0],q[1]))
