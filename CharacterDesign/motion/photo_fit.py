"""photo_fit.py POSE.json REST.json OUT.json : clothes of the photograph fitted on the posed bodies (metres inside). Shirt: cloth physics on this pose, tapered; dress: smooth push out of the skin."""
import sys,json,os; HERE='/path/to/CharacterDesign/'; sys.path.insert(0,HERE+'garments'); sys.argv,A=sys.argv[:1],sys.argv[1:]
from posedrape import *
from scipy.sparse.csgraph import connected_components as cc
P,Q=json.load(open(A[0])),json.load(open(A[1])); g=lambda D,n:np.array(D[n]['V'],float)/100; tri=lambda n:np.array(P[n]['F'],int); arm=np.load(ROOT+'motion/data/arm_mask.npy'); AT=np.load(ROOT+'motion/data/arm_t.npy'); O={}
FLIP=(lambda V,F:np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]])).sum()<0)(g(P,'Enzo_Q.Body')-g(P,'Enzo_Q.Body').mean(0),tri('Enzo_Q.Body')); print('Q flip',FLIP)
def orient(V,F): return F[:,::-1].copy() if FLIP else F
def isl(n): V=P[n]['V']; F=tri(n); return cc(coo_matrix((np.ones(3*len(F)),(F.ravel(),np.roll(F,1,1).ravel())),shape=(len(V),)*2))[1]
def join(L):
    o=np.cumsum([0]+[len(v) for v,f in L]); return np.vstack([v for v,f in L]),np.vstack([f+k for (v,f),k in zip(L,o)])
def body(who,noarm=False):
    V=g(P,who+'.Body'); F=orient(V,tri(who+'.Body')); f=g(P,who+'.Face'); FF=orient(f,tri(who+'.Face')); low=f[:,2]<f[:,2].max()-.24
    if noarm: F=F[~arm[F].any(1)]
    return join([(V,F),(f,FF[low[FF].all(1)])])
def edges(F): return np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0)
def sides(who):
    """trunk and arms as two obstacles that overlap at the shoulder; their open edges do not count"""
    V=g(P,who+'.Body'); F=orient(V,tri(who+'.Body')); f=g(P,who+'.Face'); FF=orient(f,tri(who+'.Face')); low=f[:,2]<f[:,2].max()-.23; nv=np.vstack([V,f]); o=len(V); a=AT[F]
    t=np.vstack([F[(a<9).all(1)],FF[low[FF].all(1)]+o]); r=F[(a>-3).all(1)]; return [(nv,q,np.isin(q,border(q)).any(1)) for q in(t,r)]
def group(who,n):
    """arm part of a garment: the nearest skin in the making pose"""
    b=g(Q,who+'.Body'); return AT[cKDTree(b).query(g(Q,n))[1]]>8
border=lambda F:(lambda u,c:np.unique(u[c==1]))(*np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0,return_counts=True))
def push(X,F,S,grp,gap,n=25,r=.05,sm_=6,keep=None):
    """smooth lift until no point is nearer than gap to the skin"""
    X=X.copy(); L=lap(len(X),edges(F)); W=0 if keep is None else keep
    for k in range(n):
        D=np.zeros_like(X); need=np.zeros(len(X))
        for (BV,BF,bad),q in zip(S,(~grp,grp)):
            if not q.any(): continue
            N=vnormals(BV,BF); pt,nn,f,bc,sd=nearest(X[q],BV,BF,N,rad=r); ok=(f>=0)&~bad[f.clip(0)]; e=np.where(ok,np.maximum(gap-sd,0),0); need[q]=e; D[q]=(N[BF[f.clip(0)]]*bc[...,None]).sum(1)*e[:,None]
        if k==0: print('Q push: points under %.1f mm: %d, deepest %.1f mm'%(gap*1e3,(need>0).sum(),need.max()*1e3))
        if need.max()<3e-4: break
        for _ in range(sm_): Z=L@D; D=np.where((np.linalg.norm(Z,axis=1)>np.linalg.norm(D,axis=1))[:,None],Z,.5*D+.5*Z)
        X+=D
    i=need.argmax(); print('Q push end: worst %.2f mm short at %s, rounds %d'%(need.max()*1e3,(X[i]*100).round(1),k)); return X
E=lambda k,d:float(os.environ.get(k,d))
# ---- Enzo's neck: the head stands UP cm higher (photo.py fit); the lower edge of the neck goes back to the body, the skin between stretches evenly
from scipy.sparse.linalg import spsolve
from scipy.sparse import diags
UP=E('UP',3.0)*.94/100; n='Enzo_Q.Face'; V=g(P,n); FACE0=V.copy(); F=tri(n); l=isl(n); m=np.nonzero(l==np.bincount(l).argmax())[0]; v=V[m]; ya=np.radians(12); d=(v-[.123,-.10,1.599])@[-np.sin(ya),np.cos(ya),0]
hi=v[:,2]>1.515+(.10-d)*.5; lo=v[:,2]<1.47+(.10-d)*.25; Lw=lap(len(V),edges(F)).tocsr()[m][:,m].tocsr(); fr=~(hi|lo); u=np.where(lo,1.,0.); I=(diags(np.ones(len(m)))-Lw).tocsr(); u[fr]=spsolve(I[fr][:,fr].tocsc(),-I[fr][:,~fr]@u[~fr]); W=V.copy(); W[m]-=np.outer(u,[0,-.4/3*UP,UP]); print('Q neck: fixed head %d, fixed base %d, stretched %d'%(hi.sum(),lo.sum(),fr.sum())); O[n]=(W*100).tolist(); P[n]['V']=(W*100).tolist()
# ---- dress
n='PM_Dress'; V=g(P,n); F=tri(n); l=isl(n); top=l==np.argsort(-np.bincount(l))[1]; S=sides('Maria40_P'); gr=np.zeros(len(V),bool); X=V.copy(); i=np.nonzero(top)[0]; inv=-np.ones(len(V),int); inv[i]=np.arange(len(i)); Ft=orient(None,inv[F[top[F].all(1)]])
X[i]=push(V[i],Ft,S,gr[i],E('DG',.0035)); print('Q dress moved max %.1f mm'%(np.linalg.norm(X-V,axis=1).max()*1e3)); O[n]=(X*100).tolist()
# ---- shirt
n='PE_Shirt'; V=g(P,n); R=g(Q,n); F=tri(n); l=isl(n); m=l==np.bincount(l).argmax(); i=np.nonzero(m)[0]; inv=-np.ones(len(V),int); inv[i]=np.arange(len(i)); Fs=orient(None,inv[F[m[F].all(1)]]); r=R[i]; x=V[i]; zb=x[:,2].min(); zr=r[:,2].min(); rx=r[:,0]-np.median(r[:,0])
C=make(r,Fs,rho=.15,kw=1200,kf=900,ks=35,B=E('B',2.2e-4),press=.25,long=E('PL',-.03),wide=lambda c:-E('PW',.03)-E('TAP',.09)*np.exp(-((c[:,2]-zr-.11)/.09)**2)*(abs(c[:,0]-np.median(r[:,0]))<.22)); C.x=x.copy(); C.thick[:]=.0035; exclude(C,r,.007)
SV,SF=body('Enzo_Q'); mv=g(P,'Maria40_P.Body'); mf=orient(mv,tri('Maria40_P.Body')); hand=arm&(np.linalg.norm(mv-x.mean(0),axis=1)<.36); mf=mf[hand[mf].all(1)]; bv,bf=join([(SV,SF),(mv,mf)]); N=vnormals(bv,bf)
j=l==np.argsort(-np.bincount(l))[1]; col=cKDTree(V[j]).query(x)[0]   # collar
k=np.maximum(1-sm(x[:,2],zb+.035,zb+.06),1-sm(col,.004,.02)); S=sides('Enzo_Q'); gr=group('Enzo_Q',n)[i]; C.x=push(C.x,Fs,S,gr,.003,n=12); t=C.x.copy()
C.w=np.where(k>.985,0,C.w); C.pins={int(a):(t[a],float(4+400*k[a]**2)) for a in np.nonzero((k>.01)&(k<=.985))[0]}; C.run(int(E('FR',90)),lambda _:(bv,bv,N,bf),rself=.004,mu=.12,damp=3.,nsub=16,fps=60,quiet=False)
Y=C.x.copy(); L=lap(len(Y),edges(Fs))
for _ in range(3): Y=np.where((k>.98)[:,None],Y,.5*Y+.5*(L@Y))
Y=push(Y,Fs,S,gr,.0025,n=8); Z=V.copy(); Z[i]=Y; o=np.nonzero(~m)[0]; Z[o]=carry(V[o],x,Y); Z[o]=layers(V[o],Z[o],x,Y,Fs)
for a in np.unique(l[o]):
    q=np.nonzero(l==a)[0]
    if np.ptp(V[q],axis=0).max()<.03: Z[q]=rigid(V[q],Z[q])
def gir(X,z): p=X[abs(X[:,2]-z)<.008][:,:2]; p=p[abs(p[:,0]-np.median(p[:,0]))<.21]; return np.ptp(p[:,0])*100,np.ptp(p[:,1])*100
print('Q width/depth cm before, after',[(round(z-zb,2),*[round(a,1) for a in gir(x,z)+gir(Y,z)]) for z in(zb+.06,zb+.1,zb+.15,zb+.2)]); w=1-sm(Z[:,2],zb+.045,zb+.062); c=np.median(Z[Z[:,2]<zb+.05][:,:2],0); Z[:,:2]-=(Z[:,:2]-c)*(.09*w*(AT[cKDTree(g(Q,'Enzo_Q.Body')).query(R)[1]]<8))[:,None]; Z[:,2]+=.012*(1-sm(Z[:,2],zb,zb+.03)); O[n]=(Z*100).tolist()
# ---- Enzo's neck skin goes a little inwards where the shirt or the collar lies on it (no mask on the still face)
n='Enzo_Q.Face'; W=np.array(O[n])/100; V0=FACE0; F=tri(n); l=isl(n); m=np.nonzero(l==np.bincount(l).argmax())[0]; W0=W.copy(); fn=vnormals(W,orient(None,F))
zc=Z[np.argsort(-np.bincount(isl('PE_Shirt')))[1]==isl('PE_Shirt')]; near=cKDTree(Z).query(W)[0]; dep=E('SINK',.0065)*(1-sm(near,.008,.024))*(1-sm(W[:,2],zc[:,2].max()-.012,zc[:,2].max()+.006)); dep[l!=np.bincount(l).argmax()]=0
# points on a texture seam are double: weld them, so that no slot opens
key=np.unique(V0.round(6),axis=0,return_inverse=True)[1].ravel(); nk=key.max()+1; cnt=np.bincount(key,minlength=nk); av=lambda a:(np.bincount(key,a,nk)/cnt)[key]; FK=key[F]; LK=lap(nk,edges(FK)); fn=np.stack([av(fn[:,k]) for k in range(3)],1); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-9
dk=np.bincount(key,dep,nk)/cnt
for _ in range(6): dk=.5*dk+.5*(LK@dk)
dep=dk[key]; dep[l!=np.bincount(l).argmax()]=0; W-=fn*dep[:,None]; print('Q neck skin inwards: %d points, max %.1f mm'%((dep>1e-3).sum(),dep.max()*1e3)); O[n]=(W*100).tolist()
# ---- the collar stands off the neck all round (one amount for each direction, so that the collar keeps its shape)
ls=isl('PE_Shirt'); cz=np.nonzero(ls==np.argsort(-np.bincount(ls))[1])[0]; Fo=orient(None,F); wt=1-sm(cKDTree(Z[cz]).query(Z)[0],.004,.035); q=np.nonzero(wt>.5)[0]; nk=W[m][(abs(W[m][:,2]-1.50)<.03)]; ctr=np.array([np.median(Z[cz][:,0]),(Z[cz][:,1].min()+Z[cz][:,1].max())/2])
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
for rd in range(3):
    nn=vnormals(W,Fo); pt,_,f_,bc,sd=nearest(Z[q],W,Fo,rad=.03); need=np.where(f_>=0,np.clip(E('CG',.004)-sd,0,.022),0); th=np.degrees(np.arctan2(*(Z[:,:2]-ctr).T[::-1]))%360; b=np.zeros(72); np.maximum.at(b,(th[q]//5).astype(int),need); print('Q collar in the neck: %d points, worst %.1f mm'%((need>E('CG',.004)).sum(),(need.max()-E('CG',.004))*1e3))
    b=gaussian_filter1d(maximum_filter1d(b,5,mode='wrap'),1.6,mode='wrap'); amt=np.interp(th,np.arange(72)*5+2.5,b,period=360)*wt; rr=Z[:,:2]-ctr; Z[:,:2]+=rr/(np.linalg.norm(rr,axis=1)[:,None]+1e-6)*amt[:,None]
O['PE_Shirt']=(Z*100).tolist(); json.dump(O,open(A[2],'w'))
