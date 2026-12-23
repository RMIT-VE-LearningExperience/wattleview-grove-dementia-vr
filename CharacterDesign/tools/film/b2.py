import sys; R='/path/to/CharacterDesign/'; sys.path[:0]=[R+'garments']
import numpy as np, posedrape as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=np.load(R+'Saved/star15/drape/maria.npz',allow_pickle=True); S=np.load(R+'Saved/star15/pm11.npz',allow_pickle=True); G=D['Maria_Cardigan.V']if'Maria_Cardigan.V' in D.files else pd.Part(D,'Maria_Cardigan',pd.Skel('maria','Maria82_R2_skel',30)).V
fig,ax=plt.subplots(2,3,figsize=(18,10))
for r,(X,n) in enumerate(((G,'rest'),(S['Maria_Cardigan.P'],'posed'))):
    T=X[8494:8494+13*263].reshape(263,13,3); c=T.mean(1); w=np.linalg.norm(T-c[:,None],axis=2); print(n,'section',(T[131]-c[131]).round(4).tolist(),'width',(2*w.max(1)*1000).round(0)[90:175:5],'step mm',(np.linalg.norm(np.diff(c,axis=0),axis=1)*1000).round(1)[90:175:5])
    for a,(i,j) in zip(ax[r],((0,2),(0,1),(1,2))):
        for m in range(13): a.plot(T[85:180,m,i],T[85:180,m,j],lw=.7)
        a.plot(c[85:180,i],c[85:180,j],'k'); a.set_title(n); a.axis('equal')
plt.savefig('/tmp/s17/p/ring.png',dpi=70)
