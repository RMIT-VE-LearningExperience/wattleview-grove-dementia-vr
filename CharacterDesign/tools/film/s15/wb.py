import sys; npz=sys.argv[1]; sys.path.insert(0,'/path/to/CharacterDesign/garments'); sys.argv=['x']
from posedrape import *
D=np.load(ROOT+'Saved/star15/drape/david.npz',allow_pickle=True); N=np.load(npz,allow_pickle=True); sk=Skel('david',KEYS['david'],165,quiet=True); tr=Part(D,'David_Trousers',sk); po=Part(D,'David_Polo',sk)
bf=np.isin(tr.Fm,[i for i,q in enumerate(tr.mat) if q=='M_belt']); bp=np.unique(tr.F[bf]); T=N['David_Trousers.P']*MY; Q=N['David_Polo.P']*MY
for nm,V,TV in(('rest',tr.V,None),('posed',T,None)):
    PV=po.V if nm=='rest' else Q
    # points of the polo and of the trouser islands over the belt surface
    a=nearest(PV,V,tr.F[bf],rad=.012); k=(a[2]>=0)&(a[4]>-.0002); print(nm,'polo over belt',k.sum())
    for i in np.unique(tr.isl):
        q=tr.isl==i
        if q.sum()<20 or np.isin(np.nonzero(q)[0],bp).any(): continue
        z=tr.V[q,2]
        if z.max()<1.04: continue
        a=nearest(V[q],V,tr.F[bf],rad=.012); k=(a[2]>=0)&(a[4]>-.0002); m=np.unique(tr.Fm[np.isin(tr.F[:,0],np.nonzero(q)[0])]); print(nm,'island',i,q.sum(),[tr.mat[x] for x in m],'z',z.min().round(3),z.max().round(3),'x',tr.V[q,0].min().round(2),tr.V[q,0].max().round(2),'over belt',k.sum(),'of near',(a[2]>=0).sum())
