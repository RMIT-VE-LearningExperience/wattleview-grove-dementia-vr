"""hat.py: canvas sun hat on the gardener's own head (GA.json), moved to Enzo's head bone; 100 % head bone -> work/Enzo_Hat.npz"""
import json,sys; from tailor import *
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter
b=Body('enzo'); g=json.load(open(HERE+'/work/GA.json')); V=np.array(g['Face'])/100*np.array([1,-1,1]); h0=np.array([-.006,-.132,158.901])/100*np.array([1,-1,1]); V=V-h0+b.j('head'); H=b.j('head')
V=V[V[:,2]>H[2]+.02]; T=V[abs(V[:,0])<.03][:,2].max(); print('Q skull top above head bone',round(T-H[2],4),'x',np.ptp(V[:,0]).round(3))
# band plane, tilted back a little
ZF,ZB=T-.064,T-.094; yF,yB=V[:,1].min(),V[:,1].max(); CY=(V[V[:,2]>T-.08][:,1].min()+V[V[:,2]>T-.08][:,1].max())/2; pl=lambda y:ZF+(ZB-ZF)*(y-(CY-.10))/.20; sl=np.arctan((ZF-ZB)/.20)
s=V[abs(V[:,2]-pl(V[:,1]))<.010]; p=s[:,:2]-[0,CY]; h=p[ConvexHull(p).vertices]; h=np.vstack([h,h[:1]]); e=np.concatenate([np.linspace(a,c,60)[:-1] for a,c in zip(h[:-1],h[1:])]); NA=144; th=np.arange(NA)/NA*2*np.pi; a=np.arctan2(e[:,0],-e[:,1])%(2*np.pi); o=np.argsort(a); R0=np.interp(th,a[o],np.hypot(*e.T)[o],period=2*np.pi); R0=.5*(R0+np.roll(R0[::-1],1)); from scipy.ndimage import gaussian_filter1d as g1; R0=g1(R0,3,mode='wrap')+.0115
dr=np.stack([np.sin(th),-np.cos(th)],1); print('Q band girth',round(float(np.linalg.norm(np.diff(np.vstack([dr*R0[:,None],dr[:1]*R0[0]]),axis=0),axis=1).sum()),3))
rng=np.random.default_rng(8)
def P(scale,z,add=0.,o=0.): # scale of the band outline, z above the band plane, add = metres outwards
    r=R0*scale+add; x=r*dr[:,0]; y=CY+r*dr[:,1]*(1.0); return np.stack([x,y,pl(y)+z],1)
HC=.110; me=Mesh(); M='M_hat'; TH=.0022
# crown: rows from the band up and over the top to the centre
rows=[];lab=[]
for v in np.linspace(0,1,15): sc=1-.05*v-.10*v**2.2; rows.append((sc,HC*v*.88,0))
for a_ in np.linspace(0,np.pi/2,6)[1:]: rows.append((.85,HC*.88+.0165*np.sin(a_),-.0170*(1-np.cos(a_))))
top=HC*.88+.0165
for w in np.linspace(.90,.0,15): u=w; rows.append((.85*u , top-.021*float(smooth01(1-w,.10,.62))+.0015*float(smooth01(1-w,.0,.15)) ,-.0170*u))
G=np.stack([P(*r) for r in rows],1); n_r=G.shape[1]
nzv=gaussian_filter(rng.normal(size=(NA,n_r)),(7,2.6),mode=('wrap','nearest')); nzv/=abs(nzv).max(); fade=np.interp(np.arange(n_r),[0,3,8,n_r-8,n_r-1],[0,.25,1,1,0]); N_=unit(np.cross(np.roll(G,-1,0)-np.roll(G,1,0),np.gradient(G,axis=1))); N_*=np.sign((N_[:,5]*(G[:,5]-G[:,5].mean(0))).sum()); G+=N_*(nzv*fade*.0032)[...,None]
# front pinch of the crown: soft hollow at both front sides
for a0 in(.62,-.62): d=((th-a0+np.pi)%(2*np.pi)-np.pi); G-=N_*(.0055*np.exp(-(d/.30)**2)[:,None]*np.exp(-((np.arange(n_r)-14)/4.5)**2)[None])[...,None]
def uvg(G): s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(G[:,0],-1,0)-G[:,0],axis=1))]; v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0))]; return np.stack(np.broadcast_arrays(s[:,None],v[None]),-1)
def sheet(G,mat,part,U=None): me.grid(G,uvg(G) if U is None else U,mat,part,closed=True)
Up=np.concatenate([uvg(G)[:, :20], uvg(G)[:, 19:20]*0+np.concatenate([G[:,19:20,:2],G[:1,19:20,:2]],0)],1)
sheet(G[:,:20],M,'crown'); g2=G[:,19:]; me.grid(g2,np.concatenate([g2,g2[:1]],0)[...,:2],M,'crown',closed=True)
sheet((G-N_*.0024)[:,:20][:,::-1],'M_hat_in','lining')
me.grid((G-N_*.0024)[:,19:],np.concatenate([g2,g2[:1]],0)[...,:2],'M_hat_in','lining',closed=True)
# ridges: seam round the top, two side seams
def ringridge(j,w=.0022,up=.0011,off=0): c=G[:,j]; t=unit(G[:,j+1]-G[:,j-1]); n=N_[:,j]; sheet(np.stack([c+t*w*x+n*y for x,y in((-1.3,-.0006),(-.5,up),(.5,up),(1.3,-.0006))],1),M,'seam')
ringridge(15); 
def st_ring(P0,W,n,w=.0011,off=.0008): sheet(np.stack([P0-W*w/2+n*off,P0+W*w/2+n*off],1),'M_hat_stitch','stitch')
j=17; st_ring(G[:,j],unit(G[:,j+1]-G[:,j-1]),N_[:,j]); j=13; st_ring(G[:,j],unit(G[:,j+1]-G[:,j-1]),N_[:,j])
for a0 in(np.pi/2,3*np.pi/2):
    i=int(round(a0/(2*np.pi)*NA)); c=G[i,:20]; n=N_[i,:20]; t=unit(G[(i+1)%NA,:20]-G[i-1,:20]); r_=np.stack([c+t*x+n*y for x,y in((-.0028,-.0006),(-.0011,.0011),(.0011,.0011),(.0028,-.0006))],1); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; me.grid(r_,np.stack(np.broadcast_arrays(s_[:,None],np.array([0,.002,.004,.006])[None]),-1),M,'seam')
# brim
WB=.088; K=22; w=np.linspace(0,1,K); wave=.0045*np.sin(2*th+.4)+.0028*np.sin(3*th+1.9)+.0016*np.sin(5*th); side=np.sin(th)**2; back=np.clip(-np.cos(th),0,1)
drop=lambda u:-(.010*u+(.017+.007*side+.004*back)*u**1.8)+wave*u**1.6
B=np.stack([P(1.,0,.0)*0+np.stack([(R0+.001+WB*u*(1+.05*np.cos(th)))*dr[:,0],CY+(R0+.001+WB*u*(1+.05*np.cos(th)))*dr[:,1],0*th],1) for u in w],1)
for k,u in enumerate(w): B[:,k,2]=pl(CY+R0*dr[:,1])+(B[:,k,1]-(CY+R0*dr[:,1]))*(-np.tan(sl))*.75+drop(u)
Nb=unit(np.cross(np.roll(B,-1,0)-np.roll(B,1,0),np.gradient(B,axis=1))); Nb*=np.sign(Nb[...,2].sum()); ridge=np.zeros(K); 
Ub=np.concatenate([B,B[:1]],0)[...,:2]; o=unit(B[:,-1]-B[:,-2])
full=np.concatenate([B+Nb*TH/2,(B[:,-1]+o*TH*.45)[:,None],(B-Nb*TH/2)[:,::-1]],1); Uf=np.concatenate([Ub,Ub[:,-1:],Ub[:,::-1]],1); me.grid(full,Uf,M,'brim',closed=True)
for u in(.16,.32,.48,.64,.80,.955): # sewn rows
    f=u*(K-1); i=int(f); q=B[:,i]*(1-(f-i))+B[:,min(i+1,K-1)]*(f-i); W_=unit(B[:,-1]-B[:,0]); n=Nb[:,i]
    st_ring(q,W_,n,off=TH/2+.0004); st_ring(q,W_,-n,off=TH/2+.0004)
q=B[:,-1]; W_=unit(B[:,-1]-B[:,-3]); n=Nb[:,-1]; bind=np.stack([q-W_*.0075+n*(TH/2-.0002),q-W_*.0072+n*(TH/2+.0009),q+n*(TH/2+.0010),q+W_*.0019,q-n*(TH/2+.0010),q-W_*.0072-n*(TH/2+.0009),q-W_*.0075-n*(TH/2-.0002)],1); sheet(bind,M,'binding')
# hat band with an overlap at the left side
j0,j1=0,0; hb=.030; vb=np.linspace(-.001,hb,7); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,:20].mean(0),axis=0),axis=1))]
def atv(v,off): 
    out=[]
    for i in range(NA): s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[i,:14],axis=0),axis=1))]; out.append([np.interp(np.maximum(v,0),s_,G[i,:14,k])+off*np.interp(np.maximum(v,0),s_,N_[i,:14,k])+(0 if k<2 else np.minimum(v,0)) for k in range(3)])
    return np.array(out).transpose(0,2,1)
bo=atv(vb,.0032); bi=atv(vb,.0004); sheet(np.concatenate([bi[:,:1],bo,bi[:,-1:]],1),'M_hat_band','band'); 
i0=int(NA*.27); idx=np.arange(i0,i0+9)%NA; kn=atv(np.linspace(.001,hb+.0015,7),.0058)[idx]; ki=atv(np.linspace(.001,hb+.0015,7),.003)[idx]; Gk=np.concatenate([ki[:,:1],kn,ki[:,-1:]],1); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Gk[:,3],axis=0),axis=1))]; me.grid(Gk,np.stack(np.broadcast_arrays(s_[:,None],np.linspace(0,.04,9)[None]),-1),'M_hat_band','band')
for i in(0,-1): q=np.stack([kn[i],ki[i]],1); me.grid(q,np.zeros((7,2,2)),'M_hat_band','band')
# air holes: two at each side
an=np.linspace(0,2*np.pi,17)
for a0 in(1.30,1.84,-1.30,-1.84):
    i=int(round((a0%(2*np.pi))/(2*np.pi)*NA))%NA; c=G[i,10]; n=N_[i,10]; a1=unit(np.cross(n,[0,0,1.])); a2=np.cross(n,a1); rg=lambda r,h:c+n*h+r*(np.cos(an)[:,None]*a1+np.sin(an)[:,None]*a2)
    me.grid(np.stack([rg(.0052,-.0004),rg(.0050,.0009),rg(.0038,.0015),rg(.0027,.0007)],1),np.zeros((17,4,2)),'M_hat_metal','eyelet'); me.grid(np.stack([rg(.0028,.0006),rg(.0002,.0005)],1),np.zeros((17,2,2)),'M_hat_hole','eyelet')
d=me.done(); W=np.zeros((len(d['V']),len(b.bn))); W[:,b.ix['head']]=1; d['R']=d['V']; d['W']=W; d['bones']=np.array(b.bn); d=orient(d,b); del d['V']; np.savez_compressed(HERE+'/work/Enzo_Hat.npz',**d); print('Q hat tris',len(tris(d['F'])),'z over skull',round(G[...,2].max()-T,4),'dent over skull',round(G[:,-1,2].mean()-T,4))
q=V[V[:,2]>T-.03]; inn=G-N_*.0024; kd=cKDTree(inn.reshape(-1,3)); dd,j=kd.query(V[V[:,2]>pl(V[:,1])+.005]); sg=((V[V[:,2]>pl(V[:,1])+.005]-inn.reshape(-1,3)[j])*N_.reshape(-1,3)[j]).sum(1); print('Q skin nearest to hat mm',(-sg.max()*1000).round(1))
