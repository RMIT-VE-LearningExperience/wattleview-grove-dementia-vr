"""clipcheck.py FACE_MASK BODY_MASK POSED_0.json POSED_1.json ... : clipping in real poses, before a render. POSED_0 = calm standing pose (reference).
Visible skin over a garment, and an inner garment over an outer garment, that is not there in the reference pose. Prints the number, the largest depth (cm), the place. With OUT_FACE / OUT_BODY in the environment: writes a mask that also hides the skin which comes through the cloth in one of the poses (and is never free skin)."""
import sys,os; sys.path.insert(0,'motion'); from poke import *; from PIL import Image; from scipy.spatial import cKDTree
def rays2(o,d,A,B,C,mx):
    out=np.full(len(o),np.inf)
    if not len(o): return out
    mid=(A+B+C)/3; rad=np.linalg.norm(A-mid,axis=1).max(); K=cKDTree(mid).query_ball_point(o,mx+min(rad,4)); n=np.array([len(k) for k in K]); r=np.repeat(np.arange(len(o)),n)
    if not len(r): return out
    k=np.concatenate([np.array(x,int) for x in K if len(x)]); e1,e2=B[k]-A[k],C[k]-A[k]; D=d[r]; h=np.cross(D,e2); a=(e1*h).sum(1); a=np.where(abs(a)<1e-9,1e-9,a); s=o[r]-A[k]; u=(s*h).sum(1)/a; q=np.cross(s,e1); v=(D*q).sum(1)/a; t=(e2*q).sum(1)/a; m=(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<mx); np.minimum.at(out,r[m],t[m]); return out
TMP=os.environ.get('WDIR','/tmp/star3/'); G={k:json.load(open(TMP+'w_%s.json'%k)) for k in os.environ.get('GARM','Blouse,Trousers,Cardigan').split(',')}; PO=sys.argv[3:]; S=1024
UV={k:json.load(open(TMP+'uv_%s.json'%k)) for k in('Face','Body')}; MK={k:np.array(Image.open(f).convert('L')) for k,f in zip(('Face','Body'),sys.argv[1:3])}
D0=json.load(open(PO[0])); VIS={}
for k in UV:
    v=np.zeros(len(D0[k]['V']),bool)
    for t,u in zip(D0[k]['T'],UV[k]):
        for i,(a,b) in zip(t,u): v[i]|=MK[k][int((b%1)*S)%S,int((a%1)*S)%S]>127
    VIS[k]=v
def sleeve(w):   # cloth points that follow an arm
    nm=[b[1] for b in w['B']]; return np.array([any(x in nm[max(l,key=lambda k:k[1])[0]] for x in('upperarm','lowerarm','hand')) if l else False for l in w['W']])
SL={k:sleeve(w) for k,w in G.items()}; orient=lambda V,N:-N if (N*(V-V.mean(0))*[1,1,0]).sum()<0 else N
def inside(h,cl):
    """hand points inside the outline of the trunk clothes: depth in cm"""
    o=np.zeros(len(h)); c=cl[:,:2].mean(0); zb=lambda p:np.floor(p[:,2]/1.5).astype(int); ab=lambda p:np.floor(np.degrees(np.arctan2(p[:,1]-c[1],p[:,0]-c[0]))/4).astype(int); R={}
    for z,a,r in zip(zb(cl),ab(cl),np.hypot(*(cl[:,:2]-c).T)): R[(z,a)]=max(R.get((z,a),0),r)
    for i,(z,a,r) in enumerate(zip(zb(h),ab(h),np.hypot(*(h[:,:2]-c).T))): o[i]=max(0,R.get((z,a),0)-r)
    return o
J0=json.load(open(PO[0]+'.j')); V0=np.array(D0['Body']['V'])   # arm skin = visible skin that lies near the bones of the forearm or the hand
def seg(p,a,b): a,b=np.array(a[:3]),np.array(b[:3]); t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1)
ARM=np.nonzero(VIS['Body']&(np.min([seg(V0,J0[a+k],J0[b+k]) for k in 'lr' for a,b in(('lowerarm_','hand_'),('hand_','middle_02_'),('hand_','index_02_'),('hand_','pinky_02_'),('thumb_01_','thumb_03_'))],0)<4.2)&(np.min([seg(V0,J0[a],J0[b]) for a,b in(('thigh_l','calf_l'),('thigh_r','calf_r'))],0)>4))[0]
ref={}; acc={}; bad=0
for n,po in enumerate(PO):
    D=json.load(open(po)); J=json.load(open(po+'.j')); C={k:lbs(w,J)[0] for k,w in G.items()}; line=[]
    def pair(tag,V,T,cloth,sel,N=None,only=None):
        global bad
        T=np.array(T); CT=np.array(G[cloth]['T']); CT=CT if only is None else CT[only[CT].any(1)]; c=C[cloth];
        if not len(CT): x=np.full(len(V),np.inf); return x<0,x,x
        N=normals(V,T) if N is None else N
        near=np.nonzero(sel)[0]; near=near[cKDTree(c).query(V[near])[0]<2.5]; a,b,e=(c[CT[:,j]] for j in range(3)); up=np.full(len(V),np.inf); dn=up.copy(); up[near]=rays2(V[near],N[near],a,b,e,3.); dn[near]=rays2(V[near],-N[near],a,b,e,1.5); ov=np.isfinite(dn)&~np.isfinite(up); return ov,dn,up
    for k in('Face','Body'):
        V=np.array(D[k]['V']); T=np.array(D[k]['T']); N=normals(V,T); N=-N if (N*(V-V.mean(0))).sum()<0 else N; z=C['Cardigan' if 'Cardigan' in C else list(C)[-1]][:,2].max()+1; al=[]
        for g in G:
            ov,dn,up=pair(k,V,T,g,V[:,2]<z,N,SL[g] if k=='Body' else None); ov0=ref.setdefault((k,g),ov); m=ov&VIS[k]&(dn>.06); new=m&~ov0; A=acc.setdefault((k,g),[np.zeros(len(V),bool),np.zeros(len(V),bool)]); A[0]|=ov&(dn>.03); al.append(np.isfinite(up))
            if new.any(): bad+=1; line.append(f"{k} over {g}: {new.sum()} points, {dn[new].max():.2f} cm, z {V[new][:,2].mean():.0f} x {V[new][:,0].mean():.0f}")
        cov=np.any(al,0)|np.any([acc[(k,g)][0] for g in G],0); fr=~np.any(al,0)
        for g in G: acc[(k,g)][1]|=fr&~ov if g==list(G)[-1] else False
    V=np.array(D['Body']['V'])[ARM]; cl=np.concatenate([C[g][~SL[g]] for g in G]); dp=inside(V,cl); d0=ref.setdefault('hand',dp); nw=(dp>.35)&(d0<.35)
    if nw.sum()>5: line.append(f"HAND/ARM INSIDE the trunk clothes: {nw.sum()} points, {dp[nw].max():.1f} cm, z {V[nw][:,2].mean():.0f} x {V[nw][:,0].mean():.0f}")
    L=list(G)
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            V=C[L[i]]; T=np.array(G[L[i]]['T']); N=orient(V,normals(V,T)); ov,dn,up=pair('',V,T,L[j],np.ones(len(V),bool),N); ov0=ref.setdefault((L[i],L[j]),ov|(~np.isfinite(up)&~np.isfinite(dn)&False)); new=ov&~ov0&(dn>.12)&(dn<1.)
            if new.sum()>3: line.append(f"{L[i]} over {L[j]}: {new.sum()} points, {dn[new].max():.2f} cm, z {V[new][:,2].mean():.0f} x {V[new][:,0].mean():.0f}")
    print(os.path.basename(po),'CLEAN' if not line else '; '.join(line))
for k in('Face','Body'):
    out=os.environ.get('OUT_'+k.upper())
    if not out: continue
    hide=np.any([acc[(k,g)][0] for g in G],0)&~acc[(k,list(G)[-1])][1]; M=MK[k].copy(); T=D0[k]['T']; c=0
    for t,u in zip(T,UV[k]):
        h=hide[list(t)].astype(float)
        if not h.any(): continue
        q=np.array(u)%1.0001*S; lo=np.floor(q.min(0)-1).astype(int).clip(0,S-1); hi=np.ceil(q.max(0)+1).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); a,b,e=q; d=(b[0]-a[0])*(e[1]-a[1])-(e[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        w1=((X-a[0])*(e[1]-a[1])-(e[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; m=(w1>-.1)&(w2>-.1)&(w1+w2<1.1)&(h[0]*(1-w1-w2)+h[1]*w1+h[2]*w2>.45); M[lo[1]:hi[1]+1,lo[0]:hi[0]+1][m]=0; c+=1
    Image.fromarray(M).convert('RGB').save(out); print('MASK',k,'points hidden',int(hide.sum()),'visible before',int((hide&VIS[k]).sum()),out)
