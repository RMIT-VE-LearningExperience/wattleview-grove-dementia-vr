"""collarfix.py FOLDER WHO shirt.npz OUT_DIR [apron.npz] : after motionfix.py. The chest, the shoulders and the collar take the weights of the skin directly under them (with the corrective joints), so that the skin does not come through when the head turns. The apron straps and the bib, or the lanyard, take the weights of the shirt under them. The posed (approved) shape does not change.
env SL=1 also the lower part of short sleeves; IT smooth steps, K neighbours, Z0 Z1 cm below the collar top: start and end of the soft change, HN part of the skin weight on the collar"""
import sys,os
D,WHO=os.path.abspath(sys.argv[1]),sys.argv[2]; SH,OUT=os.path.abspath(sys.argv[3]),os.path.abspath(sys.argv[4]); AP=os.path.abspath(sys.argv[5]) if len(sys.argv)>5 else None; os.chdir(D); sys.path.insert(0,D); from tailor import *
import numpy as np; from scipy.spatial import cKDTree; E_=lambda k,d:float(os.environ.get(k,d)); os.makedirs(OUT,exist_ok=True)
b=Body(WHO); S=b.posed(1.); d=dict(np.load(SH,allow_pickle=True)); V=b.skin(d['R'],d['W'],1.); W=d['W'].astype(float); used=np.unique(b.F); kd=cKDTree(S[used]); BW=b.W[used]
def skinw(P,k,soft=.004): dd,j=kd.query(P,k); w=1/(dd+soft)**2; w/=w.sum(1,keepdims=True); return (BW[j]*w[...,None]).sum(1),dd[:,0]
tri=lambda F:np.vstack([F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]) if F.shape[1]==4 else F
def topn(W,n=8): ix_=np.argsort(-W,1)[:,n:]; W=W.copy(); np.put_along_axis(W,ix_,0,1); W[W<.004]=0; return W/W.sum(1,keepdims=True)
sm=lambda x,a,b_:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
# weld points at the same place, so that the seams stay closed
_,u,inv=np.unique(np.round(V*2e4).astype(int),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); E=edges(tri(d['F'])); E=inv[E]; E=E[E[:,0]!=E[:,1]]; A=lap(len(u),E); X=V[u]
N,dist=skinw(X,int(E_('K',6))); zt=X[:,2].max(); up=sm(X[:,2],zt-E_('Z0',26)/100,zt-E_('Z1',16)/100); 
sh=np.mean([b.skin(b.j('upperarm_'+k)[None],np.eye(len(b.bn))[[b.ix['upperarm_'+k]]],1.)[0] for k in 'lr'],0); hw=np.mean([abs(b.skin(b.j('upperarm_'+k)[None],np.eye(len(b.bn))[[b.ix['upperarm_'+k]]],1.)[0][0]) for k in 'lr'])
side=1-sm(abs(X[:,0]),hw-E_('X0',4)/100,hw+.005); f=up*side
if E_('SL',0):   # sleeve edge: the lower part of a short sleeve swells with the muscles, as the skin does
    for k in 'lr':
        J=[b.skin(b.j(n+k)[None],np.eye(len(b.bn))[[b.ix[n+k]]],1.)[0] for n in('upperarm_','lowerarm_')]; ax=J[1]-J[0]; L=np.linalg.norm(ax); ax/=L; q=X-J[0]; s_=q@ax/L; rad=np.linalg.norm(q-np.outer(q@ax,ax),axis=1); arm=W[u][:,[i for i,n in enumerate(b.bn) if n.endswith('_'+k) and ('upperarm' in n or 'lowerarm' in n or 'bicep' in n or 'tricep' in n)]].sum(1); g=sm(s_,.18,.5)*(rad<.13)*sm(arm,.45,.8); f=np.maximum(f,g); print('Q sleeve',k,'points',int((g>.5).sum()),'skin gap mm',np.round(dist[g>.5].min()*1000,1) if (g>.5).any() else None)
f=f[:,None]; M=W[u]*(1-f)+N*f
for _ in range(int(E_('IT',8))): M=M*(1-.5*f)+.5*f*(A@M)
Wn=topn(M)[inv]; far=np.linalg.norm(V-X[inv],axis=1).max(); keep=f[inv][:,0]<1e-6; Wn[keep]=W[keep]
# loose small pieces stay rigid
if 'part' in d:
    from scipy.sparse.csgraph import connected_components as cc
    nc,lb=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(u),len(u))),directed=False); lb=lb[inv]
    for c in np.unique(lb[np.isin(d['part'],['button','thread'])]): q=lb==c; Wn[q]=topn(Wn[q].mean(0)[None])[0]
d['R']=b.unskin(V,Wn,1.); d['W']=Wn; n_=os.path.basename(SH); np.savez_compressed(OUT+'/'+n_,**d); print('Q',n_,'posed error mm %.4f'%(abs(b.skin(d['R'],Wn,1.)-V).max()*1000),'changed',int((~keep).sum()),'of',len(V))
if AP:
    a=dict(np.load(AP,allow_pickle=True)); P=b.skin(a['R'],a['W'],1.); k2=cKDTree(V); dd,j=k2.query(P,12); w=1/(dd+.006)**2; w/=w.sum(1,keepdims=True); Q=(Wn[j]*w[...,None]).sum(1); lo=zt-E_('A0',50)/100; g=(sm(P[:,2],lo,lo+.12)*(1-sm(dd[:,0],.03,.06)))[:,None]; ln=a['part']=='lanyard'
    if ln.any(): g=(g[:,0]*ln*sm(P[:,2],P[ln][:,2].min()+.08,P[ln][:,2].min()+.18))[:,None]   # card and clip stay as they are
    Q=a['W']*(1-g)+Q*g
    _,u,inv=np.unique(np.round(P*2e4).astype(int),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); E=inv[edges(tri(a['F']))]; E=E[E[:,0]!=E[:,1]]; A=lap(len(u),E); Q=Q[u]; gg=g[u]
    for _ in range(6): Q=Q*(1-.5*gg)+.5*gg*(A@Q)
    Q=topn(Q)[inv]; from scipy.sparse.csgraph import connected_components as cc
    nc,lb=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(u),len(u))),directed=False); lb=lb[inv]
    for c in [] if ln.any() else np.unique(lb[np.isin(a['part'],['buckle','rivet','pen','tool'])]): q=lb==c; Q[q]=topn(Q[q].mean(0)[None])[0]
    Q[g[:,0]<1e-6]=a['W'][g[:,0]<1e-6]; a['R']=b.unskin(P,Q,1.); a['W']=Q; np.savez_compressed(OUT+'/'+os.path.basename(AP),**a); print('Q',os.path.basename(AP),'posed error mm %.4f'%(abs(b.skin(a['R'],Q,1.)-P).max()*1000))
