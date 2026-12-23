"""gap.py FOLDER WHO live.json file.npz [apron.npz] : without the editor: moves the skin and the shirt with the real joints (motion/live.py) and measures how far the skin comes out of the cloth near the collar and the upper chest, and how far the straps sink into the shirt."""
import sys,os,json
D,WHO,LV=os.path.abspath(sys.argv[1]),sys.argv[2],os.path.abspath(sys.argv[3]); FL=[os.path.abspath(p) for p in sys.argv[4:]]; os.chdir(D); sys.path.insert(0,D); from tailor import *
import numpy as np; from scipy.spatial.transform import Rotation as Ro; from scipy.spatial import cKDTree
b=Body(WHO); L=json.load(open(LV)); ix={n:i for i,n in enumerate(L['N'])}; J=b.d['poseW']; C=np.diag([.01,-.01,.01]); s_=np.diag([1,-1,1.])
def rel(k):
    A=np.array([L['D'][k][ix[n]] for n in b.bn]); B=np.array([L['D']['i1'][ix[n]] for n in b.bn]); R=Ro.from_quat(A[:,3:]).as_matrix()@Ro.from_quat(B[:,3:]).as_matrix().transpose(0,2,1); R=s_@R@s_; return R,(A[:,:3]-B[:,:3])@C
def move(V,W,k):
    R,d=rel(k); T=J+d-np.einsum('nij,nj->ni',R,J); return np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',W,R),V)+W@T
def normals(V,F): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
S0=b.posed(1.); Sn=normals(S0,b.F); g=dict(np.load(FL[0],allow_pickle=True)); V0=b.skin(g['R'],g['W'],1.); W=g['W']; zc=V0[:,2].max(); ok=(V0[:,2]>zc-.26)&(abs(V0[:,0])<.17)
# each cloth point and its skin point in the ref pose; clearance = distance along the skin normal
def pairs(P,Q,Qn,lim):
    d,j=cKDTree(Q).query(P); c=((P-Q[j])*Qn[j]).sum(1); return j,c,d<lim
if __name__=='__main__':
    j,c0,near=pairs(V0,S0,Sn,.03); m=ok&near; print('cloth points',m.sum(),'clearance mm: 5%% %.1f median %.1f'%tuple(np.percentile(c0[m],[5,50])*1000))
    if len(FL)>1: a=dict(np.load(FL[1],allow_pickle=True)); A0=b.skin(a['R'],a['W'],1.); mt=A0[:,2]>zc-.32; VN=None; dj,jj=cKDTree(V0).query(A0); ma=mt&(dj<.02)
    for k in L['D']:
        S=move(S0,b.W,k); V=move(V0,W,k); n=np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',b.W,rel(k)[0]),Sn); n/=np.linalg.norm(n,axis=1,keepdims=True); c=((V-S[j])*n[j]).sum(1); dc=(c-c0)[m]*1000; slide=np.linalg.norm(((V-S[j])-n[j]*c[:,None]),axis=1)[m]*1000
        x='%-4s skin out of cloth: %5.1f %% of points, change of clearance mm 1%% %.1f 5%% %.1f 95%% %.1f | slide 95%% %.0f'%(k,100*(c[m]<-.0005).mean(),*np.percentile(dc,[1,5,95]),np.percentile(slide,95))
        if len(FL)>1: A=move(A0,a['W'],k); nn=n[j[jj]]; q=(((A-V[jj])*nn).sum(1)-((A0-V0[jj])*Sn[j[jj]]).sum(1))[ma]*1000; x+=' | straps against shirt mm 1%% %.1f 5%% %.1f 95%% %.1f'%tuple(np.percentile(q,[1,5,95]))
        print(x)
