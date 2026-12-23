import json,numpy as np
from collections import Counter
P=json.load(open('/tmp/s15/pose.json')); O=json.load(open('/tmp/s15/fit.json')); print({k:len(v['V']) for k,v in P.items()})
v=np.array(P['Enzo_Q.Face']['V'])/100; f=np.array(P['Enzo_Q.Face']['F']); w=np.array(O['Enzo_Q.Face'])/100
u,inv=np.unique(v.round(5),axis=0,return_inverse=True); g=inv[f]; e=np.sort(np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1)
c=Counter(map(tuple,e)); b=np.array([k for k,n in c.items() if n==1]); bi=np.unique(b); q=u[bi]; m=(q[:,2]<1.60)
first=np.zeros(len(u),int); first[inv]=np.arange(len(v)); ids=first[bi][m]
print('edge points low',m.sum()); a=v[ids]; d=(w[ids]-a)*100; cx=a[:,:2].mean(0); an=np.degrees(np.arctan2(a[:,1]-cx[1],a[:,0]-cx[0]))
for lo in range(-180,180,30):
    s=(an>=lo)&(an<lo+30)
    if s.any(): print(lo,'n',s.sum(),'z',a[s,2].min().round(3),a[s,2].max().round(3),'moved z',d[s,2].min().round(2),d[s,2].max().round(2))
B=np.array(P['Enzo_Q.Body']['V'])/100
from scipy.spatial import cKDTree
print('gap to the body mm',np.percentile(cKDTree(B).query(w[ids])[0]*1e3,[0,50,90,100]).round(1))
