"""comb.py OUT.npz "opts": the MetaHuman hair item Hair_M_Layered (105521 strands) on Enzo's head: fit, comb back behind the ears, cut at the nape."""
import numpy as np,json,sys
from scipy.spatial import cKDTree
O=dict(comb=1.,nape=21.5,side=18.5,frac=1.,vol=1.,seed=3,lock=1); O.update(eval('dict(%s)'%(sys.argv[2] if len(sys.argv)>2 else '')))
H='/path/to/CharacterDesign/garments/hair/data/'
F=np.array(json.load(open(H+'Enzo_F5.verts.json')),float).reshape(-1,3)[:24049]; T=np.array(json.load(open(H+'face_tris.json')))[:,[0,2,1]]; top=F[:,2].max()
N=np.zeros_like(F); fn=np.cross(F[T[:,1]]-F[T[:,0]],F[T[:,2]]-F[T[:,0]]); [np.add.at(N,T[:,i],fn) for i in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
c0=F[F[:,2]>top-16].mean(0); h=F[:,2]>top-12; print('normals out %.2f'%((N[h]*(F[h]-c0)).sum(1)>0).mean())
rng=np.random.default_rng(O['seed']); P=np.load(O.get('src','ML')+'.npy').astype(float)
if O['frac']<1: P=P[rng.random(len(P))<O['frac']]
kd=cKDTree(F); sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# 1 fit the roots to the scalp
r=P[:,0]; q=r[rng.permutation(len(r))[:9000]]; s=np.ones(3); t=np.array([0,0,top-.4-r[:,2].max()])
for it in range(60):
    X=q*s+t; d,i=kd.query(X); w=d<=np.quantile(d,.95); A,B=q[w],F[i[w]]
    for k in range(3): am,bm=A[:,k].mean(),B[:,k].mean(); s[k]=np.clip(((A[:,k]-am)*(B[:,k]-bm)).sum()/((A[:,k]-am)**2).sum(),.94,1.10); t[k]=bm-s[k]*am
P=P*s+t; d,i=kd.query(P[:,0]); print('fit scale',s.round(3),'shift',t.round(2),'root distance med %.2f p95 %.2f'%(np.median(d),np.quantile(d,.95)))
r=P[:,0]; dv=F[i]-r; kr=cKDTree(r); _,nb=kr.query(r,k=60); dv=dv[nb].mean(1); P+=dv[:,None]; 
M=P.shape[1]
if O.get('thin'):   # a soft hairline: near the edge at the forehead and temple fewer hairs, and shorter
    r=P[:,0]; dn=cKDTree(r).query(F)[0]; bare=F[(dn>.45)&(F[:,2]>top-13)&(F[:,1]>-4)]; ed=cKDTree(bare).query(r)[0]; w_=sm(-3,0,r[:,1]); keep=1-w_*(1-(.10+.90*sm(.35,.35+O['thin'],ed))); q_=rng.random(len(P))<keep; k_=(1-w_*.35*(1-sm(.3,.3+O['thin'],ed)))[:,None,None]*np.ones(1); P=P[:,:1]+(P-P[:,:1])*np.where((top-r[:,2]>5)[:,None,None],k_,1); P=P[q_]; print('hairline: left out',(~q_).sum())
if O.get('grow') or O.get('growb'):   # a little longer: side strands * (1+grow), strands behind the ear and at the back * (1+growb)
    r=P[:,:1]; dr=top-r[...,2]; bk=sm(-1,-5,r[...,1]); k=1+O.get('grow',0)*sm(2,6,dr)*(1-bk)+O.get('growb',0)*sm(3,9,dr)*bk; P=r+(P-r)*k[...,None]
if O.get('puff'):   # volume: away from the head, soft from the root
    r=P[:,:1]; a0=np.array([0,c0[1],top-11.]); d_=P-a0; d_/=np.linalg.norm(d_,axis=2)[...,None]; tq=np.linspace(0,1,M); P=P+d_*(O['puff']*sm(0,.45,tq)*(1-.35*sm(.5,1,tq)))[None,:,None]*(1-.7*sm(12,17,top-P[...,2]))[...,None]*(1+O.get('spuff',0)*sm(3,6,np.abs(P[...,0]))*sm(3,6,top-P[...,2]))[...,None]
u=np.linspace(0,1,M)
ear=F[(F[:,2]>top-20)&(F[:,2]<top-9)]; e=ear[np.abs(ear[:,0])>np.abs(ear[:,0]).max()-1.]; ey=e[:,1].mean(); ez=top-e[:,2].max(); print('ear y %.1f..%.1f depth %.1f..%.1f x %.1f'%(e[:,1].min(),e[:,1].max(),ez,top-e[:,2].min(),np.abs(e[:,0]).max()))
# locks: strands with near roots move together
nc=int(O.get('nc',900)); cc=P[rng.permutation(len(P))[:nc],0]; own=cKDTree(cc).query(P[:,0])[1]; cl=(rng.random(nc)-.5)[own]; ph=(rng.random(nc)*6.28)[own]
# 2 comb: the front and side curtains go back with the depth
if O['comb']:
    al=np.concatenate([np.zeros((len(P),1)),np.linalg.norm(np.diff(P,axis=1),axis=2).cumsum(1)],1); rw=sm(0.,O.get('free',5.),al)   # the root stays, the strand bends back
    x,y,z=P[...,0].copy(),P[...,1].copy(),P[...,2].copy(); dd=top-z; yb=ey-1.0+O.get('edge',1.)*(1.5*cl[:,None]-.35*np.clip(rng.exponential(1.,len(P)),0,4)[:,None])   # no hard line behind the ear
    a=sm(O.get('d0',4.),O.get('d1',11.),dd)*O['comb']*rw*sm(3.,6.,np.abs(x)); b0=yb-O.get('soft',6.); fr=np.clip(y-b0,0,None); L_=O.get('soft',6.); y2=b0+L_*(1-np.exp(-fr/L_)); y2=np.where(fr>0,y2,y)
    P[...,1]=y*(1-a)+y2*a
    # hair that goes back also rises a little over the ear
    P[...,2]+=O.get('lift',.12)*(y-P[...,1])*sm(0,3,al)
    w=sm(8.,20.,top-P[...,2])*rw; P[...,0]*=1-O.get('slim',.16)*w; P[...,1]=np.where(P[...,1]<-6,P[...,1]+O.get('slimb',.8)*w,P[...,1])
# 3 cut
dd=top-P[...,2]; ax=np.abs(P[...,0]); lx=O['nape']+(O['side']-O['nape'])*sm(2.5,8.,ax)
nse=np.interp(rng.random(len(P)),[0,.7,.95,1],[-1.6,0,.5,1.1]); lim=lx+nse[:,None]*O.get('rag',1.); ov=dd>lim; has=ov.any(1); k=np.where(has,ov.argmax(1),M-1).astype(float)
k0=np.clip(k.astype(int)-1,0,M-1); j=np.arange(len(P)); f=(lim[j,k0]-dd[j,k0])/np.maximum(dd[j,k.astype(int)]-dd[j,k0],1e-3); end=np.where(has,k0+np.clip(f,0,1),M-1.)
ix=end[:,None]*u; lo=np.minimum(ix.astype(int),M-2); g=(ix-lo)[...,None]; P=P[j[:,None],lo]*(1-g)+P[j[:,None],lo+1]*g; P=P[end>3]; print('cut',has.sum(),'left',len(P))
# 3b soft wave, all in the lower half
al=np.concatenate([np.zeros((len(P),1)),np.linalg.norm(np.diff(P,axis=1),axis=2).cumsum(1)],1); ph=ph[end>3] if len(ph)!=len(P) else ph; dd=top-P[...,2]
w=(O.get('wave',.35)*sm(5,13,dd)+O.get('swave',0)*sm(3,7,dd)*(1-sm(11,15,dd))*sm(4,6.5,np.abs(P[...,0])))*sm(1,O.get('wr',5),al); an=2*np.pi*al/O.get('wl',7.5)+.35*ph[:,None]; out=np.stack([P[...,0],P[...,1]-(ey-1),0*an],-1); out/=np.linalg.norm(out,axis=-1)[...,None]+1e-6; side=np.stack([-out[...,1],out[...,0],0*an],-1)
P=P+out*(w*np.sin(an))[...,None]+side*(.8*w*np.cos(an+ph[:,None]))[...,None]
# 4 volume and end bend toward the neck
if O.get('tuck',0): dd=top-P[...,2]; w=sm(15,O['nape'],dd); P[...,1]+=O['tuck']*w*sm(-2,-7,P[...,1]); P[...,0]*=1-.06*w*O['tuck']
# 5 out of the skin
for it in range(3):
    d,i=kd.query(P.reshape(-1,3),distance_upper_bound=3.); ok=np.isfinite(d); i=np.where(ok,i,0); hh=((P.reshape(-1,3)-F[i])*N[i]).sum(1); w=(.12*np.minimum(1,np.arange(M)/4))[None].repeat(len(P),0).ravel(); mv=np.where(ok&(hh<w)&(d<2.2),w-hh,0.); P=(P.reshape(-1,3)+N[i]*mv[:,None]).reshape(-1,M,3); print('pushed',(mv>0).sum(),mv.max().round(2))
# 6 smooth the strands a little where they were moved
for it in range(int(O.get('smooth',3))): P[:,1:-1]=.5*P[:,1:-1]+.25*(P[:,:-2]+P[:,2:])
if O['lock']:
    fr_=lambda x,d,o:(x,(lambda m:F[m,1].max())((np.abs(F[:,0]-x)<.5)&(np.abs(F[:,2]-top+d)<.5))+o,top-d)
    def lock(c,n,sp):
        c=np.array(c,float); tt=np.linspace(0,len(c)-1,M); o_=np.empty((M,3))
        for k,xx in enumerate(tt):
            i=min(int(xx),len(c)-2); f=xx-i; p=[c[max(i-1,0)],c[i],c[i+1],c[min(i+2,len(c)-1)]]; o_[k]=.5*((2*p[1])+(-p[0]+p[2])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(-p[0]+3*p[1]-3*p[2]+p[3])*f**3)
        o=rng.normal(size=(n,3))*sp; tl_=(rng.uniform(.8,1.,n)[:,None]*u)[...,None]; idx=tl_[...,0]*(M-1); l0=np.minimum(idx.astype(int),M-2); g_=(idx-l0)[...,None]; b_=o_[l0]*(1-g_)+o_[l0+1]*g_
        return b_+o[:,None]*(1-.7*sm(0,1,u*1.2))[None,:,None]
    nl=int(170*O['frac']+20); P=np.concatenate([P,lock([fr_(3.0,3.6,-.3),fr_(3.5,2.9,1.0),fr_(4.6,3.4,1.5),fr_(5.5,4.8,.9),fr_(5.9,6.4,.5),fr_(5.7,7.7,.4),fr_(6.1,8.7,.5)],nl,.34),lock([fr_(4.0,3.9,-.3),fr_(4.7,3.4,1.0),fr_(5.9,4.2,1.1),fr_(6.6,5.6,.8),fr_(6.9,7.0,.5),fr_(6.7,8.2,.45)],nl//2,.30)])
np.save(sys.argv[1],P.astype(np.float32)); print('strands',len(P),'bounds',P.reshape(-1,3).min(0).round(1),P.reshape(-1,3).max(0).round(1))
