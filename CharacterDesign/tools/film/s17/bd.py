import sys; sys.path.insert(0,'garments'); sys.argv=sys.argv[:1]
import numpy as np, posedrape as pd
from collections import defaultdict
D=np.load('Saved/star15/drape/david.npz',allow_pickle=True); p=pd.Part(D,'David_Polo',pd.Skel('david','David_R2_skel',30)); G=p.V; F=p.F
E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,c=np.unique(E,axis=0,return_counts=True); b=u[c==1]
for a,z in((0,7229),(7229,9140),(9140,9194),(9527,9611)):
    m=b[(b[:,0]>=a)&(b[:,0]<z)]; adj=defaultdict(list); [ (adj[x].append(y),adj[y].append(x)) for x,y in m]; seen=set(); L=[]
    for s in adj:
        if s in seen: continue
        q=[s]; comp=[]
        while q:
            x=q.pop()
            if x in seen: continue
            seen.add(x); comp.append(x); q+=adj[x]
        L.append(comp)
    print(a,'boundary loops',[(len(l),G[l].min(0).round(3).tolist(),G[l].max(0).round(3).tolist()) for l in L][:8])
j=np.arange(9140,9194); print(G[j][:12].round(4).tolist())
m=b[(b[:,0]>=7229)&(b[:,0]<9140)]; adj=defaultdict(list); [ (adj[x].append(y),adj[y].append(x)) for x,y in m]
B=np.load('/tmp/s17/p/bp.npz',allow_pickle=True)['David_Polo.1']; loop=[m[0,0]]; prev=-1
while True:
    n=[x for x in adj[loop[-1]] if x!=prev and x not in loop[1:]]; prev=loop[-1]
    if not n or n[0]==loop[0]: break
    loop.append(n[0])
print('LOOP',len(loop)); [print(i,G[i].round(4).tolist(),B[i].round(4).tolist()) for i in loop if G[i][0]<0 and G[i][1]>.078]
print('degrees',{len(v) for v in adj.values()})
