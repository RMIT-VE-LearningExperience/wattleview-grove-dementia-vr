import numpy as np; D=np.load('/tmp/s17/p/a.npz',allow_pickle=True); R=np.load('/path/to/CharacterDesign/Saved/star15/drape/david.npz',allow_pickle=True); isl=R['David_Polo.isl']; V=R['David_Polo.V']; u,c=np.unique(isl,return_counts=True)
for i in u[np.argsort(-c)][:14]:
    q=isl==i; print(i,q.sum(),'rest',V[q].min(0).round(3),V[q].max(0).round(3),'posed',D['David_Polo.0'][q].min(0).round(3),D['David_Polo.0'][q].max(0).round(3))
o={k:D[k] for k in D.files}
for n in('Body','FaceHead','David_Polo','David_Badge'): o[n+'.1']=R[n+'.V']
np.savez('/tmp/s17/p/r.npz',**o)
