"""motionfix.py FOLDER WHO OUT_DIR : new skin weights for the draped shirt, so that it can move. The posed (approved) shape does not change.
FOLDER men2 or gardener (its shirt.py and work/). Sleeve cloth: arm skin only. Body cloth: trunk skin only, with arm weight only high on the shoulder. Then made even along the cloth.
Writes OUT_DIR/<Who>_<Polo|Shirt>.npz. Never writes to work/."""
import sys,os
D,WHO,OUT=os.path.abspath(sys.argv[1]),sys.argv[2],os.path.abspath(sys.argv[3]); os.makedirs(OUT,exist_ok=True); os.chdir(D); sys.path.insert(0,D); sys.argv=['shirt.py',WHO,'nosim']
s=open(D+'/shirt.py').read(); __file__=D+'/shirt.py'; s=s.replace("/work/{Who}_Trousers.npz","/work/enzo_trousers_full.npz") if 'gardener' in D else s; exec(s[:s.index("exec(open(HERE+'/shirt_finish")])
n_=WHO.capitalize()+('_Polo' if WHO=='david' else '_Shirt'); d=dict(np.load(D+f'/work/{n_}.npz',allow_pickle=True)); X=C.x if not hasattr(C,'X') else C.X; IT=int(os.environ.get('IT',26))
# which panel
sl=np.zeros(len(X)); np.add.at(sl,C.g,np.isin(np.array(C.names)[C.pid],['SL','SR']).astype(float)); sl/=np.bincount(C.g,minlength=len(X)); left=np.zeros(len(X)); np.add.at(left,C.g,(np.array(C.names)[C.pid]=='SL').astype(float))
P=b.posed(1.); W0=mainW(b,b.W); G=lambda *k:b.group(k); armb=G('upperarm','lowerarm','hand'); aw=W0[:,armb].sum(1)+0*W0[:,0]; fing=b.W[:,G('hand','index','middle','ring','pinky','thumb')].sum(1)
def near(V,ok,k=30):
    kd=cKDTree(P[ok]); dd,j=kd.query(V,k); w=1/(dd+.012)**2; w/=w.sum(1,keepdims=True); return (W0[ok][j]*w[...,None]).sum(1)
sideL=P[:,0]>0
Wt=near(X,aw<.04); Wb=near(X,fing<.2)                       # trunk only; both
W=np.zeros_like(Wt); 
for sg,k in((True,'l'),(False,'r')):
    sh=b.skin(b.j('upperarm_'+k)[None],np.eye(len(b.bn))[[b.ix['upperarm_'+k]]],1.)[0]; me_=(X[:,0]>0)==sg; Wa=near(X,(aw>.45)&(sideL==sg)&(fing<.6))
    up=smooth01(X[:,2],sh[2]-.035,sh[2]+.035)[:,None]*.9; body=Wt*(1-up)+Wb*up; a=sl[:,None]; w=Wa*a+body*(1-a); W[me_]=w[me_]
A=lap(len(X),edges(C.F))
for _ in range(IT): W=.5*W+.5*(A@W)
W=top4(W)
V=b.skin(d['R'],d['W'],1.)
# each loose piece belongs to the sleeve or to the body: a cuff that touches the trunk must not take trunk weights (this made spikes)
from scipy.sparse.csgraph import connected_components as cc
E_=edges(tris(d['F'])); nc,lb=cc(coo_matrix((np.ones(len(E_)),(E_[:,0],E_[:,1])),shape=(len(V),len(V))),directed=False); cN=vnormals(X,C.F)
def onto(V,F):
    pt,n,f,bc,sd=nearest(V,X,F,cN,.12); f=np.maximum(f,0); return np.einsum('vk,vkb->vb',bc,W[F[f]]),(bc*sl[F[f]]).sum(1),np.linalg.norm(pt-V,axis=1)
Wn,SLv,far=onto(V,C.F); Ws,ss_,fs=onto(V,C.F[sl[C.F].min(1)>.4]); Wb2,sb_,fb=onto(V,C.F[sl[C.F].max(1)<.6]); kX=cKDTree(X); dx,jx=kX.query(V); nfix=0
for c in range(nc):
    q=lb==c; m=np.median(SLv[q]); 
    if (dx[q]<1e-6).mean()>.5: continue            # the cloth itself: exact points below
    if np.ptp(SLv[q])>.3 and abs(m-.5)>.3 and not (d['part'][q]=='seam').all(): A_=(Ws,ss_) if m>.5 else (Wb2,sb_); bad=q&(abs(SLv-m)>.3)&((fs if m>.5 else fb)<.012); Wn[bad],SLv[bad]=A_[0][bad],A_[1][bad]; nfix+=bad.sum()
ex=dx<1e-6; Wn[ex]=W[jx[ex]]; SLv[ex]=sl[jx[ex]]; print('Q exact cloth points',ex.sum(),'far mm 99%% %.1f'%(np.percentile(far,99)*1000),'points put back on their own side',nfix)
# points that differ much from their neighbours along the garment
LL=lap(len(V),E_); 
for _ in range(6):
    m=LL@SLv; bad=abs(SLv-m)>.35; Wn[bad]=(LL@Wn)[bad]; SLv[bad]=m[bad]
    if _ in(0,5): print('Q jumps',int(bad.sum()))
col=np.isin(d['part'],['collar']); Wn=np.where(col[:,None],d['W'],Wn) if 'KEEPCOL' in os.environ else Wn
# rigid buttons: one weight for each loose piece that is small
for c in np.unique(lb[np.isin(d['part'],['button','thread'])]): q=lb==c; Wn[q]=Wn[q].mean(0)
Wn=top4(Wn); d['R']=b.unskin(V,Wn,1.); d['W']=Wn; np.savez_compressed(OUT+f'/{n_}.npz',**d)
print('Q',n_,'posed error mm %.4f'%(abs(b.skin(d['R'],Wn,1.)-V).max()*1000),'arm weight on body cloth: before %.2f after %.2f'%tuple(q[(V[:,2]<sh[2]-.25)&(SLv<.01)][:,armb].sum(1).max() for q in(np.load(D+f'/work/{n_}.npz')['W'],Wn)))
if WHO=='david':   # the lanyard follows the new polo; card and clip are rigid with the mean weight of the polo under the card
    g_=dict(np.load(D+'/work/David_Badge.npz',allow_pickle=True)); Vb=b.skin(g_['R'],g_['W'],1.); ln=g_['part']=='lanyard'; kd=cKDTree(X); dd,j=kd.query(Vb,8); w=1/(dd+.004)**2; w/=w.sum(1,keepdims=True); Wb_=(W[j]*w[...,None]).sum(1)
    r=Wb_[~ln].mean(0); zt=Vb[ln][:,2].min(); t=1-smooth01(Vb[:,2],zt+.01,zt+.10); t[~ln]=1; Wb_=top4(Wb_*(1-t)[:,None]+r*t[:,None]); g_['R']=b.unskin(Vb,Wb_,1.); g_['W']=Wb_; np.savez_compressed(OUT+'/David_Badge.npz',**g_); print('Q badge',[(b.bn[i],round(Wb_[~ln][0,i],2)) for i in np.where(Wb_[~ln][0]>0)[0]])
