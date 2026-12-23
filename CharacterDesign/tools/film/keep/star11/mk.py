import numpy as np
for p in ('work_m0','work_m','work'):
    z=np.load('men2_c/%s/David_Polo.npz'%p,allow_pickle=True); m=[str(x) for x in z['mats']]; i=m.index('M_polo_mark'); f=z['F'][z['M']==i]; v=np.unique(f); print(p,z['R'].shape,len(v),z['R'][v].min(0),z['R'][v].max(0),z['part'].dtype if 'part' in z else '',list(z.keys()))
