"""tuckfix.py IN.npz OUT.npz : David's polo goes behind the belt top edge everywhere (no cloth through the leather), soft change above it. Reads belt2.py for the belt ring."""
import sys; IN,OUT=sys.argv[1:3]; sys.argv=['x','david']; import os; HERE0=os.path.dirname(os.path.abspath(__file__)); src=open(HERE0+'/belt2.py').read(); exec(src[:src.index("T0,T1=")])
d=dict(np.load(IN,allow_pickle=True)); W=d['W'].astype(float); X=b.skin(d['R'],W,1.); F=tris(d['F']); u,inv=np.unique(np.round(X*2e4).astype(int),axis=0,return_inverse=True); inv=inv.ravel(); idx=np.zeros(len(u),int); idx[inv]=np.arange(len(X)); E=np.unique(np.sort(inv[edges(F)],1),axis=0); E=E[E[:,0]!=E[:,1]]; nb=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(u),)*2).tocsr(); dg=np.maximum(np.asarray(nb.sum(1)).ravel(),1)
Y=X[idx]; Y0=Y.copy(); kd=cKDTree(C_)
def excess(Y): dd,i=kd.query(Y); z=((Y-C_[i])*up[i]).sum(1); o=((Y-C_[i])*n[i]).sum(1); lim=-.0032+1.5*np.clip(z-H-.0005,0,None); return np.where((dd<.045)&(z>-.03)&(z<.030),np.clip(o-lim,0,None),0),n[i],z
D=np.zeros_like(Y)
for it in range(80):
    D=.6*D+.4*np.asarray(nb@D)/dg[:,None]; e,ni,z=excess(Y0+D); D-=ni*e[:,None]
e,_,_=excess(Y0+D); mv=np.linalg.norm(D,axis=1); print('Q tuck: moved',int((mv>2e-4).sum()),'max mm %.1f'%(mv.max()*1000),'left mm %.2f'%(e.max()*1000)); m=mv[inv]>1e-5; R=b.unskin(X+D[inv],W,1.); d['R']=d['R'].copy(); d['R'][m]=R[m]; np.savez_compressed(OUT,**d)
