import numpy as np
D=np.load('Saved/star15/drape/maria.npz',allow_pickle=True); V=D['Maria_Cardigan.V']; q=np.nonzero(D['Maria_Cardigan.isl']==8494)[0]; A={f:np.load(f'/tmp/s15/{f}.npz',allow_pickle=True) for f in('pm7','pm8')}
k=q[(V[q,0]>.01)&(V[q,2]>1.18)&(V[q,2]<1.26)&(abs(V[q,1])>.03)]
r=np.round(V[k,2]/.006); 
for a in np.unique(r):
    i=k[r==a]; i=i[np.argmin(V[i,0])]; print(np.round(V[i]*100,2),*[np.round((A[f]['Maria_Cardigan.V'][i]-V[i]*(1 if abs(A[f]['Maria_Cardigan.V'][i,1]-V[i,1])<.03 else np.array([1,-1,1])))*1000,1) for f in A],*[np.round(A[f]['Maria_Cardigan.P'][i]*100,2) for f in A])
