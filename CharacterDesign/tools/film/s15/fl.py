import sys; npz=sys.argv[1]; sys.path.insert(0,'/path/to/CharacterDesign/garments'); sys.argv=['x']
from posedrape import *
D=np.load(ROOT+'Saved/star15/drape/david.npz',allow_pickle=True); N=np.load(npz,allow_pickle=True); sk=Skel('david',KEYS['david'],165,quiet=True); tr=Part(D,'David_Trousers',sk); P=N['David_Trousers.P']*MY; m=big(tr); F=tr.F[m[tr.F].all(1)]
for nm,V in(('rest',tr.V),('posed',P)):
    for i in(31408,8974,8938):
        q=tr.isl==i; a=nearest(V[q],V,F,rad=.03); k=a[2]>=0; print(nm,i,q.sum(),'hit',k.sum(),'height mm pct 0 25 50 75 100',np.percentile(a[4][k]*1000,[0,25,50,75,100]).round(1))
for z in np.arange(.80,1.07,.03):
    q=(tr.isl==31408)&(abs(tr.V[:,2]-z)<.008); g=m&(abs(tr.V[:,2]-z)<.006)&(tr.V[:,1]>0)&(abs(tr.V[:,0])<.05); print('z %.2f'%z,q.sum(),'fly x %.3f %.3f'%(tr.V[q,0].min(),tr.V[q,0].max()) if q.any() else '', 'thick y',np.round(np.ptp(tr.V[q,1])*1000,1) if q.any() else '')
