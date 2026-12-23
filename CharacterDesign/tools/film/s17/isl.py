import sys,os; sys.path.insert(0,'garments'); sys.argv=sys.argv[:1]
import numpy as np, posedrape as pd
D=np.load('Saved/star15/drape/david.npz',allow_pickle=True); sk=pd.Skel('david','David_R2_skel',30); p=pd.Part(D,'David_Polo',sk); G=p.V; print(D['David_Polo.m'])
for i in np.unique(p.isl):
    j=np.nonzero(p.isl==i)[0]; g=G[j]
    if g[:,1].max()>.03 and abs(g[:,0]).min()<.09 and g[:,2].max()>1.5: print(i,len(j),g.min(0).round(3),g.max(0).round(3), set(D['David_Polo.Fm'][np.isin(p.F[:,0],j)].tolist()))
