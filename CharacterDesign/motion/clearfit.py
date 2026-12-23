"""clearfit.py OUT.json GARMENT(,GARMENT) POSED_0.json ... : moves the points of the clothes at the neck so that they lie outside the skin in EVERY given pose (skin calculation, no render). The offset goes back to the rest form with the turn of each point.
env GAP cm air (.22), ZR cm below the collar top (24), W_PRE prefix of the weight files (/tmp/star3/w_), FMASK=png: also writes a new face mask: hides only skin that stays covered in all poses, 1 cm inside the cloth edge; FM0=old mask, UVF=uv_Face.json. Then motion/garmform.py puts OUT.json on the asset."""
import sys,os; sys.path.insert(0,'motion'); from poke import *; from scipy.spatial import cKDTree
OUT,GS,PO=sys.argv[1],sys.argv[2].split(','),sys.argv[3:]; E=lambda k,d:type(d)(os.environ.get(k,d)); GAP=E('GAP',.22); ZR=E('ZR',24.); PRE=E('W_PRE','/tmp/star3/w_')
def closest(P,V,T,N,r=3.5):
    """signed distance and direction to the skin: nearest skin points, then their triangles (plane distance)"""
    k=cKDTree(V); d,j=k.query(P,4,distance_upper_bound=r); ok=np.isfinite(d[:,0]); w=np.where(np.isfinite(d),1/(d+.02)**2,0); j=np.where(np.isfinite(d),j,0); w/=np.maximum(w.sum(1,keepdims=True),1e-9); n=unit((N[j]*w[...,None]).sum(1)+1e-12); s=(((P[:,None]-V[j])*N[j]).sum(2)*w).sum(1); return np.where(ok,s,9.),n,d[:,0]
W={g:json.load(open(PRE+g+'.json')) for g in GS}; D=[]; 
for po in PO:
    d=json.load(open(po)); V=np.array(d['Face']['V']); T=np.array(d['Face']['T']); N=normals(V,T); N=-N if (N*(V-V.mean(0))).sum()<0 else N; D.append((V,T,N,json.load(open(po+'.j'))))
for _g in GS:
    w=W[_g]; V0=np.array(w['V']); nm=[b[1] for b in w['B']]; RB=np.array([b[2] for b in w['B']]); L=w['W']; zt=V0[:,2].max(); act=V0[:,2]>zt-ZR; off=np.zeros_like(V0); I=[(v,b,x) for v,l in enumerate(L) for b,x in l]; iv,ib,ix=(np.array(k) for k in zip(*I)); tree=cKDTree(V0); nb=tree.query_ball_point(V0,1.2)
    def back(jt,vec): # posed direction -> rest direction
        J=np.array([jt[n] for n in nm]); q=qn(qm(J[ib,3:],qi(RB[ib,3:]))); o=np.zeros_like(vec); np.add.at(o,iv,qr(qi(q),vec[iv])*ix[:,None]); return o
    for it in range(6):
        w['V']=(V0+off).tolist(); need=np.zeros_like(V0); mg=np.zeros(len(V0)); rep=[]
        for V,T,N,jt in D:
            C,ok=lbs(w,jt); s,n,dn=closest(C,V,T,N); m=act&ok&(s<GAP)&(s>-2.2); rep.append((int((act&ok&(s<.03)&(s>-2.2)).sum()),round(float(-s[m].min()) if m.any() else 0,2))); u=back(jt,n*np.where(m,GAP-s,0)[:,None]); l=np.linalg.norm(u,axis=1); b=l>mg; need[b]=u[b]; mg[b]=l[b]
        print(_g,'round',it,'points in the skin, deepest cm:',rep)
        if mg.max()<.03: break
        # neighbours go along, so that the band keeps its thickness and its smooth line
        sm=np.array([need[k][np.argmax(mg[k])] for k in nb]); sm=np.where((mg>0)[:,None]|(np.linalg.norm(sm,axis=1)>0)[:,None],sm,0)
        for _ in range(3): sm=np.array([sm[k].mean(0) for k in nb])
        off+=sm*(act)[:,None]
    w['V']=(V0+off).tolist(); q=np.linalg.norm(off,axis=1); print(_g,'moved',int((q>.01).sum()),'largest cm',q.max().round(2)); json.dump(dict(off=[(int(i),*np.round(off[i],4).tolist()) for i in np.nonzero(q>.005)[0]],n=len(V0)),open(OUT.replace('.json','_'+_g+'.json'),'w'))
if E('FMASK',''):
    from PIL import Image; G2=E('COVER',','.join(GS)).split(','); W2={g:W.get(g) or json.load(open(PRE+g+'.json')) for g in G2}; cov=None; bad=None
    for V,T,N,jt in D:
        up=np.zeros(len(V),bool); ov=np.zeros(len(V),bool)
        for g,w in W2.items():
            C,ok=lbs(w,jt); CT=np.array(w['T']); CT=CT[ok[CT].all(1)]; A,B,Q=(C[CT[:,j]] for j in range(3)); z=C[ok][:,2].max()+1; sel=np.nonzero(V[:,2]<z)[0]; r=rays(V[sel],N[sel],A,B,Q,3.5); i_=rays(V[sel]+N[sel]*.01,-N[sel],A,B,Q,1.2); u=np.isfinite(r); up[sel]|=u; ov[sel]|=np.isfinite(i_)&(i_>.03)&~u
        cov=up if cov is None else cov&up; bad=ov if bad is None else bad|ov
    V=D[0][0]; k=cKDTree(V); hide=np.array([cov[j].all() for j in k.query_ball_point(V,E('IN',1.0))]); print('MASK covered in all poses',int(cov.sum()),'hidden',int(hide.sum()),'still over the cloth',int((bad&~hide).sum()),V[bad&~hide].round(0).tolist()[:12])
    S=1024; M=np.full((S,S),255,np.uint8); UV=json.load(open(E('UVF','/tmp/star3/uv_Face.json')))
    zlow=V[:,2].min()
    for t,u in zip(json.load(open(PO[0]))['Face']['T'],UV):
        h=hide[list(t)].astype(float)
        if h.sum()<2: continue
        q=np.array(u)%1.0001*S; lo=np.floor(q.min(0)-1).astype(int).clip(0,S-1); hi=np.ceil(q.max(0)+1).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); a,b,e=q; d=(b[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        w1=((X-a[0])*(e[1]-a[1])-(e[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; m=(w1>-.1)&(w2>-.1)&(w1+w2<1.1)&(h[0]*(1-w1-w2)+h[1]*w1+h[2]*w2>.5); M[lo[1]:hi[1]+1,lo[0]:hi[0]+1][m]=0
    Image.fromarray(M).convert('RGB').save(E('FMASK','')); print('MASK written',E('FMASK',''),'black',float((M==0).mean().round(3)))
