import numpy as np,sys
for k,ns in (('maria',['Maria_Blouse','Maria_Cardigan','Trousers']),('garden',['Enzo_Shirt','Enzo_Apron','Enzo_Trousers'])):
    D=np.load(f'Saved/star15/drape/{k}.npz',allow_pickle=True)
    for n in ns:
        V=D[n+'.V'];i=D[n+'.isl'];F=D[n+'.F'];fm=D[n+'.Fm'];u,c=np.unique(i,return_counts=True)
        for j in np.argsort(-c)[:14]:
            q=i==u[j]; t=q[F[:,0]]; print(n,c[j],[str(D[n+'.m'][m]) for m in np.unique(fm[t])],V[q].min(0).round(2),V[q].max(0).round(2))
