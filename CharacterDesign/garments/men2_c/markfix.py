"""markfix.py IN OUT [DX_MM SCALE DEG] : moves the chest text of the polo outward (the lanyard touched its first letter), on the pattern of the left front; form and weights come from the cloth below it. Always read from the backup."""
import sys,numpy as np; from scipy.spatial import cKDTree
i,o=sys.argv[1:3]; dx,sc,dg=[float(a) for a in (sys.argv[3:6] or (13,.92,5))]; z=dict(np.load(i,allow_pickle=True)); F,U,M,R,W=[z[k] for k in 'FUMRW']; m=[str(a) for a in z['mats']]; K=m.index('M_polo_mark')
mk=np.where(M==K)[0]; vm=np.unique(F[mk][F[mk]>=0]); uv=np.zeros((len(R),2)); [uv.__setitem__(F[mk,k][F[mk,k]>=0],U[mk,k][F[mk,k]>=0]) for k in range(4)]
g=np.where(M==m.index('M_polo'))[0]; Q4=np.where(F[g,3]>=0,F[g,3],F[g,2]); T=np.vstack([F[g][:,[0,1,2]],np.stack([F[g,0],F[g,2],Q4],1)]); TU=np.concatenate([U[g][:,[0,1,2]],U[g][:,[0,2,3]]])
ok=(T[:,2]!=T[:,1])&(T[:,2]!=T[:,0])&(T[:,1]!=T[:,0]); T,TU=T[ok],TU[ok]; P=T; q0=uv[vm]; mid=(q0.min(0)+q0.max(0))/2; a=np.radians(dg); D=(q0-mid)*sc; q=np.stack([D[:,0]*np.cos(a)-D[:,1]*np.sin(a),D[:,0]*np.sin(a)+D[:,1]*np.cos(a)],1)+mid+[dx/1000,0]
near=(np.linalg.norm(R[T].mean(1)-R[vm].mean(0),axis=1)<.13)&(np.linalg.norm(TU.mean(1)-mid,axis=1)<.13); T,TU=T[near],TU[near]
def bary(Q):
    A,B,C=TU[:,0],TU[:,1],TU[:,2]; d=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1]); out=[]
    for x in Q:
        w1=((x[0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(x[1]-A[:,1]))/d; w2=((B[:,0]-A[:,0])*(x[1]-A[:,1])-(x[0]-A[:,0])*(B[:,1]-A[:,1]))/d; s=np.minimum(np.minimum(w1,w2),1-w1-w2); r=np.nanargmax(s); out.append((r,1-w1[r]-w2[r],w1[r],w2[r],s[r]))
    return out
N=np.zeros_like(R); n=np.cross(R[P[:,1]]-R[P[:,0]],R[P[:,2]]-R[P[:,0]]); [np.add.at(N,P[:,k],n) for k in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
f=lambda A,b:np.array([b_[1]*A[T[b_[0],0]]+b_[2]*A[T[b_[0],1]]+b_[3]*A[T[b_[0],2]] for b_ in b])
b0=bary(q0); h=((R[vm]-f(R,b0))*f(N,b0)).sum(1); print('old height mm',(h.min()*1000).round(2),(h.max()*1000).round(2),'out of panel',min(b[4] for b in b0)); b=bary(q); print('new: out of panel',min(x[4] for x in b)); nn=f(N,b); nn/=np.linalg.norm(nn,axis=1,keepdims=True)
R=R.copy();W=W.copy();U=U.copy(); R[vm]=f(R,b)+nn*np.median(np.abs(h)); W[vm]=f(W,b); un=np.zeros((len(R),2)); un[vm]=q; U[mk]=np.where((F[mk]>=0)[...,None],un[F[mk]],U[mk]); z.update(R=R,W=W,U=U); np.savez(o,**z); print('Q mark',R[vm].min(0).round(4),R[vm].max(0).round(4))
