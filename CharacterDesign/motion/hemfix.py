"""hemfix.py maria IN.npz OUT.npz : the trouser hem keeps GAP (.005 m) over the shoe in all poses of maria_live.json. Height map of the shoe, push along its normal, smooth over SIG."""
import sys,os,glob; A=sys.argv[1:]; sys.argv=sys.argv[:1]; R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path[:0]=[R+'garments',R+'motion']
import numpy as np, posedrape as pd; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as gf; from truth import T
E_=lambda k,d:float(os.environ.get(k,d)); N='Trousers'; SK='Maria82_R2_skel'; D=np.load(R+'Saved/star15/drape/maria.npz',allow_pickle=True); S=dict(np.load(A[1],allow_pickle=True))
L_=__import__('json').load(open(R+'Saved/star15/drape/maria_live.json'))['D']; fr=sorted(map(int,L_)); Ms=[pd.Skel('maria',SK,f,quiet=True).mats(1.) for f in fr]; p=pd.Part(D,N,pd.Skel('maria',SK,fr[0],quiet=True)); V=S[N+'.V']*pd.MY; V0=V.copy(); g=.003
low=np.nonzero(p.pose(Ms[0],V)[:,2]<.16)[0]; H=[]; q0=pd.Part(D,'Maria_Shoes',pd.Skel('maria',SK,fr[0],quiet=True)); VS=S['Maria_Shoes.V']*pd.MY; F=q0.F
for M in Ms:
    s=q0.pose(M,VS); lo=s[:,:2].min(0)-.02; n=np.ceil((s[:,:2].max(0)+.02-lo)/g).astype(int); h=np.full(n,-1.)
    a,b,c=s[F[:,0]],s[F[:,1]],s[F[:,2]]
    for u in np.linspace(0,1,7):
        for w in np.linspace(0,1-u,max(2,int(7*(1-u)))): q=a*(1-u-w)+b*u+c*w; i=((q[:,:2]-lo)/g).astype(int); np.maximum.at(h,(i[:,0],i[:,1]),q[:,2])
    m=h>0; hs=gf(np.where(m,h,0),1.2)/np.maximum(gf(m.astype(float),1.2),1e-6); gx,gy=np.gradient(np.where(m,hs,0),g); nn=np.stack([-gx,-gy,np.ones_like(gx)],-1); nn/=np.linalg.norm(nn,axis=-1,keepdims=True); H.append((lo,n,m,hs,nn))
gap=E_('GAP',.005); t0=cKDTree(V0[low]); nb=t0.query(V0[low],k=min(120,len(low))); G=np.exp(-.5*(nb[0]/E_('SIG',.010))**2)
def need(V):
    B=np.zeros((len(low),3)); mx=np.zeros(len(low)); cnt=[]
    for M,(lo,n,m,h,nn) in zip(Ms,H):
        P=p.pose(M,V)[low]; i=((P[:,:2]-lo)/g).astype(int); ok=((i>=0)&(i<n)).all(1); i=i.clip(0,n-1); ok&=m[i[:,0],i[:,1]]; k=nn[i[:,0],i[:,1]]; ok&=k[:,2]>.35; sd=(P[:,2]-h[i[:,0],i[:,1]])*k[:,2]; e=np.where(ok&(sd>-E_('DEEP',.012)),np.maximum(gap-sd,0),0); u=e>mx; mx[u]=e[u]; B[u]=(k*e[:,None])[u]; cnt.append(int((ok&(sd<0)&(sd>-E_('DEEP',.012))).sum()))
    return B,mx,cnt
for it in range(12):
    B,mx,c=need(V); 
    if it in(0,11): print('Q points in the shoe per pose',c,'largest need mm',(mx.max()*1000).round(1))
    d=(B[nb[1]]*G[...,None]).sum(1)/G.sum(1)[:,None]; w=np.maximum(np.linalg.norm(d,axis=1),1e-9); V[low]+=d*np.minimum(1.6,(mx/w).clip(1,1.6))[:,None]
print('Q moved max mm',(np.linalg.norm(V-V0,axis=1).max()*1000).round(1)); S[N+'.V']=V*pd.MY; S[N+'.P']=p.pose(Ms[0],V); np.savez(A[2],**S)
