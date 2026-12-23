import sys; R='/path/to/CharacterDesign/'; sys.path[:0]=[R+'garments']
import numpy as np, posedrape as pd
D=np.load(R+'Saved/star15/drape/maria.npz',allow_pickle=True); S=np.load(R+'Saved/star15/pm11.npz',allow_pickle=True); print(S.files)
sk=pd.Skel('maria','Maria82_R2_skel',30); p=pd.Part(D,'Maria_Cardigan',sk); G=p.V; F=p.F; isl=p.isl
u,c=np.unique(isl,return_counts=True); print(list(zip(u,c))[:30])
q=np.arange(8494,11915); r=G[q]; print(r.min(0),r.max(0))
# edges, index strides
e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=e[(e>=8494).all(1)&(e<11915).all(1)]; d=np.abs(e[:,0]-e[:,1]); v,n=np.unique(d,return_counts=True); o=np.argsort(-n)[:12]; print('strides',list(zip(v[o],n[o])))
for i in range(8494,8494+60,4): print(i,(G[i]*1000).round(0),end=' ')
t=np.nonzero(r[:,2]>r[:,2].max()-.004)[0]; print('\ntop idx',t[:60]+8494)
print('scale',G.min(0),G.max(0)); V=S['Maria_Cardigan.V']*pd.MY; print('rest change max mm',np.linalg.norm(V-G,axis=1)[q].max()*1000, np.linalg.norm(V-G,axis=1)[:8494].max()*1000)
