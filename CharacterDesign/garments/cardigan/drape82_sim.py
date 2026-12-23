"""drape82_sim.py IN.npz OUT.npz [thigh=.015] [shin=.05] [wide=.0] [B=5e-5] : the cloth solver of men2/tailor.py on Maria's trousers. The flat shape of each triangle is a little longer than the smooth form, so the legs get soft folds where the hem rests on the slipper."""
import sys; sys.path.insert(0,'/path/to/CharacterDesign/garments/men2'); from tailor import *
A=sys.argv[1:]; g=lambda i,d:float(A[i]) if len(A)>i else d; LT,LS,WI,BB=g(2,.015),g(3,.05),g(4,0.),g(5,5e-5); d=np.load(A[0]); V,F=d['TV'],d['TF']; n=len(V)
C=Cloth.__new__(Cloth); T=len(F); P=V[F]; nr=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); up=np.array([0,0,1.]); t=up-nr*nr[:,2:]; bad=np.linalg.norm(t,axis=1)<.2; t[bad]=np.array([0,1.,0])-nr[bad]*nr[bad][:,1:2]; t=unit(t); hx=np.cross(t,nr); z=P.mean(1)[:,2]
gl=1+np.interp(z,[.02,.10,.40,.55,.78,.84],[LS*.6,LS,LS,LT,LT,0]); gw=1+np.interp(z,[.10,.6,.80],[WI,WI,0]); hem=z<V[:,2].min()+.01
uv=np.stack([np.einsum('nij,nj->ni',P,hx)*gw[:,None],np.einsum('nij,nj->ni',P,t)*gl[:,None]],2)
C.uv=uv.reshape(-1,2); C.F0=np.arange(3*T).reshape(T,3); C.F=F.copy(); C.n=n; C.fp=np.zeros(T,int); C.names=['T']; C.x=V.copy(); C.v=np.zeros_like(V)
C.physics(rho=.27,kw=2600,kf=2200,ks=70,B=BB,press=.25,seamB=1.); C.thick[:]=.003
q=V[:,2]>.79; k=np.clip((V[:,2]-.79)/.05,0,1); C.pins={int(i):(V[i],float(5+195*k[i])) for i in np.where(q)[0]}
# obstacle: legs, and only the outer faces of the slippers
BV,BF=d['BV'],d['BF']; m=(abs(BV[:,0])<.27)&(BV[:,2]<1.02)&(BV[:,2]>.10); BF=BF[m[BF].all(1)]; SV,SF,SN=d['SV'],d['SF'],d['SN']; c=SV[SF].mean(1); ok=np.zeros(len(SF),bool)
for sg in(1,-1):
    w=SV[:,0]*sg>0; ce=np.array([SV[w,0].mean(),0,.045]); s_=c[:,0]*sg>0; r=c-ce; yb=SV[w,1].max(); r[:,1]=np.where(c[:,1]>yb-.05,c[:,1]-(yb-.05),np.where(c[:,1]<SV[w,1].min()+.05,c[:,1]-SV[w,1].min()-.05,0)); ok|=s_&((r*SN).sum(1)>.002)
VV=np.vstack([BV,SV]); FF=np.vstack([BF,SF[ok]+len(BV)]); 
# outward normals
FF=FF if True else FF; N=vnormals(VV,FF); print('Q obstacle',len(FF),'normals out %.2f'%((N[BF.ravel()]*(BV[BF.ravel()]-np.array([0,0,0]))*np.array([1,1,0])).sum(1)>0).mean())
cols=lambda k:(VV,VV,N,FF)
rng=np.random.default_rng(4); C.v+=rng.normal(size=V.shape)*.02
C.run(30,cols,g=4.,damp=8,rself=0,mu=.10,nsub=24); C.run(70,cols,damp=3,rself=0,mu=.12,nsub=24); C.run(40,cols,damp=9,rself=0,mu=.2,nsub=24)
A_=lap(n,C.E); X=.5*C.x+.5*(A_@C.x); X[V[:,2]>.84]=V[V[:,2]>.84]; np.savez(A[1],X=X); print('Q hem %.3f -> %.3f'%(V[:,2].min(),X[:,2].min()),'max move mm %.0f'%(np.linalg.norm(X-V,axis=1).max()*1000))
