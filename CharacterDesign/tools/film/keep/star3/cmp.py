import json,numpy as np
a,b,c=(np.array(json.load(open('/tmp/star3/'+f))[k]) for f,k in(('bind_David.json','Body'),('wf_David.json','Body'),('cfm_W1.json','V'))); d=b-a; g=c-a; m=np.linalg.norm(d,axis=1)>.1
print('asked: n',m.sum(),'max',np.linalg.norm(d,axis=1).max(),' got in region: mean dot share',(d[m]*g[m]).sum()/(d[m]**2).sum(),' change elsewhere max',np.linalg.norm(g[~m],axis=1).max(), 'mean',np.linalg.norm(g[~m],axis=1).mean())
n=np.linalg.norm(g,axis=1); 
for z in range(0,190,15):
    q=(a[:,2]>=z)&(a[:,2]<z+15); print(z,q.sum(),'mean %.3f max %.3f'%(n[q].mean(),n[q].max()),g[q].mean(0).round(2))
print('arms',n[abs(a[:,0])>25].mean(), 'first changed index',np.where(n>1e-4)[0][:3],np.where(n>1e-4)[0][-3:], (n>1e-4).sum())
