import sys; sys.path.insert(0,'/path/to/CharacterDesign/garments'); npz=sys.argv[1]; sys.argv=['x']
from posedrape import *
D=np.load(ROOT+'Saved/star15/drape/maria.npz',allow_pickle=True); N=np.load(npz,allow_pickle=True); print(D.files[:30])
sk=Skel('maria',KEYS['maria'],int(D['frame']) if 'frame' in D.files else 60,quiet=True); ca=Part(D,'Maria_Cardigan',sk); P=N['Maria_Cardigan.P']*MY; print(ca.mat,len(ca.V))
for i in np.unique(ca.isl):
    q=ca.isl==i; V=ca.V[q]; f=ca.Fm[np.isin(ca.F[:,0],np.nonzero(q)[0])]
    if q.sum()>15 : print(i,q.sum(),[ca.mat[x] for x in np.unique(f)],'rest x %.3f %.3f y %.3f z %.3f %.3f'%(V[:,0].min(),V[:,0].max(),V[:,1].max(),V[:,2].min(),V[:,2].max()),'posed x %.3f %.3f z %.3f %.3f'%(P[q,0].min(),P[q,0].max(),P[q,2].min(),P[q,2].max()))
q=np.nonzero(ca.isl==8494)[0]; V=ca.V[q]; X=P[q]; F=ca.F[np.isin(ca.F[:,0],q)]; inv=-np.ones(len(ca.V),int); inv[q]=np.arange(len(q)); F=inv[F]
# side by connectivity above/below: split band at the back neck is one strip -> use graph without points near x=0 & y<0.. (label via arc)
import scipy.sparse as sp, scipy.sparse.csgraph as cg
E=np.vstack([F[:,[0,1]],F[:,[1,2]]]); keep=~((V[:,1]<.0)&(abs(V[:,0])<.012)); e=E[keep[E].all(1)]; n,l=cg.connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),)*2),False); c=np.bincount(l); print('parts',np.sort(c)[::-1][:6]); A,B=np.argsort(-c)[:2]
if V[l==A,0].mean()<V[l==B,0].mean(): A,B=B,A   # A = her left (+x)
for z in np.arange(.82,1.30,.03):
    r=[]
    for s in(A,B):
        k=(l==s)&(abs(V[:,2]-z)<.008); r.append('x %.3f..%.3f y %.3f..%.3f | posed x %.3f..%.3f y %.3f..%.3f'%(V[k,0].min(),V[k,0].max(),V[k,1].min(),V[k,1].max(),X[k,0].min(),X[k,0].max(),X[k,1].min(),X[k,1].max()) if k.any() else '-')
    print('z %.2f L '%z,r[0],' R ',r[1])
