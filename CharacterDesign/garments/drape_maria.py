"""Maria: trousers, blouse (stays on the bones), cardigan open below the last button, hangs from the shoulders"""
from posedrape import *
def crotch(V,F):
    zc=np.sort(V[(abs(V[:,0])<.004)][:,2])[2]; d=np.sqrt((V[:,0]/1.1)**2+(V[:,2]-zc-.02)**2); w=1-sm(d,.05,.12); print('Q crotch z %.3f'%zc,(w>.01).sum()); return relax(V,F,w,int(EN('CR',60)))
def edge(V):
    a=lambda q:np.degrees(np.arctan2(q[:,0]-c[0],q[:,1]-c[1])); c=V[V[:,2]<.95][:,:2].mean(0); q=V[V[:,2]<.95]; aq=a(q); A=np.arange(-180,180,8); z=np.array([np.percentile(q[abs((aq-k+180)%360-180)<8,2],2) for k in A]); z=(np.roll(z,1)+2*z+np.roll(z,-1))/4; print('Q hem edge',z.round(3)[::6]); return lambda P:np.interp(a(P),np.r_[A,180],np.r_[z,z[0]])
def bands(ca,P,M):
    """above the top button the right front band lies clearly on the left one (no edges that cut each other)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    I=[i for i in np.unique(ca.isl) if (ca.isl==i).sum()>1000]; rib=[i for i in I if (ca.isl==i).sum()<5000][0]; q=np.nonzero(ca.isl==rib)[0]; V=ca.V[q]; F=ca.F[np.isin(ca.F[:,0],q)]; inv=-np.ones(len(ca.V),int); inv[q]=np.arange(len(q)); F=inv[F]
    E=np.vstack([F[:,[0,1]],F[:,[1,2]]]); k=~((V[:,1]<0)&(abs(V[:,0])<.012)); E=E[k[E].all(1)]; l=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(V),)*2),False)[1]; A,B=np.argsort(-np.bincount(l))[:2]
    if V[l==A,0].mean()<V[l==B,0].mean(): A,B=B,A
    dL=cKDTree(V[l==A]).query(ca.V)[0]; dR=cKDTree(V[l==B]).query(ca.V)[0]; z=ca.V[:,2]; zu=1-sm(z,1.09,1.16); front=ca.V[:,1]>.05; z0=.99
    # the bands and the knit beside them go back to the knitted shape + a smooth shift (no waves in the edge)
    B=ca.blend(M); dm=np.minimum(dL,dR); w=sm(z,.93,.99)*(1-sm(dm,.012,EN('BW',.05)))*(1-sm(z,1.245,1.30))*sm(ca.V[:,1],.0,.04); side=np.where((z>1.30)|(ca.V[:,1]<0),0,np.where(dL<dR,1,2)); sg=EN('BS',.02); KN=[]
    for t in(0,1,2):
        i=np.nonzero((dm<.06)&(z>.90)&(side==t))[0]; j=np.nonzero((dm<.075)&((side==t)|(side==0)|(t==0))&(z>.88))[0]; D,K=cKDTree(ca.V[j]).query(ca.V[i],200); g=np.exp(-(D/sg)**2/2); KN.append((i,j[K],g/g.sum(1)[:,None]))
    def blur(X):
        O=X.copy()
        for i,K,g in KN: O[i]=(X[K]*g[...,None]).sum(1)
        return O
    C=blur(blur(B.reshape(len(z),-1))).reshape(B.shape); G=np.einsum('nij,nj->ni',C[:,:,:3],ca.V)+C[:,:,3]; O=G+blur(blur(P-G)); print('Q bands smooth max %.1f mm'%(np.linalg.norm((O-P)*w[:,None],axis=1).max()*1000)); P=P+(O-P)*w[:,None]
    N=vnormals(P,ca.F); r=(ca.isl==rib)&front&(z>1.02)&(z<1.12); n=unit(N[r].mean(0)); n=n if n@(P[r].mean(0)-P.mean(0))>0 else -n
    wr=zu*sm(z,z0,z0+.05)*(1-sm(dR,.006,.045))*(dR<=dL)*front; wl=zu*sm(z,z0,z0+.03)*(1-sm(dL,.004,.03))*(dL<dR)*front; q1=np.zeros(len(z),bool); q1[q[l==A]]=1; wl=np.where(q1,zu*sm(z,z0,z0+.03),wl); wr=np.where(q1,0,wr)
    print('Q bands: right %d points, left %d points'%((wr>.05).sum(),(wl>.05).sum())); return P+n*(EN('BR',.0025)*wr-EN('BL',.0015)*wl)[:,None]
def go(T,sk,ref,R):
    b=T['Body']; zb=ref['spine_01'][2]; tr=T['Trousers']; bl=T['Maria_Blouse']; ca=T['Maria_Cardigan']; leg=cut(b,lambda c:c[:,2]>.07); shoes=hulls(T['Maria_Shoes'],sk,('M_slipper','M_sole'),.12); top=tr.V[:,2].max()
    m=big(tr); P,M=drape(tr,sk,collider([(leg,)]+[(q,) for q in shoes],sk),m,lambda V:sm(V[:,2],top-.05,top-.02),dict(rho=.24,kw=1800,kf=1500,ks=45,B=EN('TB',4e-5),press=.25,long=EN('TL',0),wide=EN('TW',-.05)),thick=.003,mu=.2,rself=.004,pre=crotch); R['Trousers']=P
    evenweights(ca,.96,sk); m=big(ca); zn=ref['upperarm_l'][2]+.02
    P,M=drape(ca,sk,collider([(soften(b,sk),),(bl,),(tr,tr.unpose(M,R['Trousers']))],sk),m,lambda V:sm(V[:,2]-.3*abs(V[:,0]),zn-.03,zn+.01)*.97,dict(rho=.30,kw=700,kf=450,ks=20,B=EN('PB',4e-5),press=.25,long=EN('PL',0),wide=lambda c:EN('PW',-.06)-EN('HW',.07)*(1-sm(c[:,2],.80,.90))*(abs(c[:,0])<.25)),thick=EN('PT',.005),mu=.35,rself=.005); sleeve(ca,P,b,sk,.0025); R['Maria_Cardigan']=bands(ca,hem(ca,P,edge(ca.V[m]),EN('HH',.014)),M)
    return M
