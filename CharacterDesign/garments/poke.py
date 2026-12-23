"""poke.py KEY POSED.npz [OUT.npz] : skin through the clothes, over the full take (all frames of KEY_live.json), for the rest shapes in POSED.npz (NAME.V).
For each pair (inner, outer) it counts the points of the inner surface that lie OUTSIDE of the outer cloth (more than .5 mm), without the edge of the cloth. Reports the worst frame, the depth and the place."""
from posedrape import *
PAIR=dict(david=[('Body','David_Trousers'),('Body','David_Polo'),('FaceHead','David_Polo')],maria=[('Body','Trousers'),('Body','Maria_Cardigan'),('FaceHead','Maria_Cardigan'),('Maria_Blouse','Maria_Cardigan'),('Body','Maria_Blouse'),('FaceHead','Maria_Blouse'),('Trousers','Maria_Cardigan')],garden=[('Body','Enzo_Trousers'),('Body','Enzo_Shirt'),('FaceHead','Enzo_Shirt'),('Enzo_Shirt','Enzo_Apron'),('Enzo_Trousers','Enzo_Apron'),('Body','Enzo_Gloves')])
def border(F):
    E=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,c=np.unique(E,axis=0,return_counts=True); return np.unique(u[c==1])
def armness(p,sk): c=np.array([1. if any(q in n for q in('arm','hand','index','middle','ring','pinky','thumb','wrist')) else 0. for n in sk.N])*np.array([-1 if n.endswith('_r') or '_r_' in n else 1 for n in sk.N]); return p.W@c
def cover(a,b,Fb,bd,aa,ab,rad=.09):
    """points of a that the cloth covers in the first rest shape"""
    pt,n,f,bc,sd=nearest(a.V,b.V,Fb,rad=rad); j=f.clip(0); return (f>=0)&(sd<.002)&~bd[Fb[j]].any(1)&(abs(aa-ab[Fb[j]].mean(1))<.6)
def poke(a,b,A,B,mb,Fb,bd,ma,aa,ab,rad=.012):
    """points of a outside of cloth b: signed distance along the outer normal of the cloth"""
    lo,hi=B[mb].min(0)-.03,B[mb].max(0)+.03; i=np.nonzero(((A>lo)&(A<hi)).all(1)&ma)[0]
    if not len(i): return i,np.zeros(0)
    pt,n,f,bc,sd=nearest(A[i],B,Fb,rad=rad); ok=(f>=0)&(sd>.0005); near=np.abs((A[i]-pt)); j=f.clip(0); edge=bd[Fb[j]].any(1); fl=np.linalg.norm(A[i]-pt,axis=1); ok&=~edge&(sd>.8*fl)&(abs(aa[i]-ab[Fb[j]].mean(1))<.6); return i[ok],sd[ok]
def main(key,npz,out=None):
    D=np.load(ROOT+f'Saved/star15/drape/{key}.npz',allow_pickle=True); N=np.load(npz,allow_pickle=True); fr=sorted(map(int,json.load(open(ROOT+f'Saved/star15/drape/{key}_live.json'))['D'])); names=sorted({k.split('.')[0] for k in D.files if k.endswith('.V')}); T=None; ALL={}
    for f in fr:
        sk=Skel(key,KEYS[key],f,quiet=True)
        if T is None:
            T={n:Part(D,n,sk) for n in names}; neck(T['FaceHead'],T['Body'],sk)
            G={b:(lambda m,Fb:(m,Fb,np.isin(np.arange(len(T[b].V)),border(Fb))))(big(T[b]),T[b].F[big(T[b])[T[b].F].all(1)]) for _,b in PAIR[key]}; AR={n:armness(T[n],sk) for n in names}
            CO={(a,b):cover(T[a],T[b],G[b][1],G[b][2],AR[a],AR[b])&(big(T[a]) if a not in('Body','FaceHead') else True) for a,b in PAIR[key]}
            for n in names: T[n].V=N[n+'.V']*MY if n+'.V' in N.files else T[n].V
        M=sk.mats(1.); X={n:T[n].pose(M) for n in {q for p in PAIR[key] for q in p}}
        for a,b in PAIR[key]:
            m,Fb,bd=G[b]; i,s=poke(T[a],T[b],X[a],X[b],m,Fb,bd,CO[a,b],AR[a],AR[b]); ALL.setdefault((a,b),[]).append((f,i,s))
    for (a,b),L in ALL.items():
        w=max(L,key=lambda x:len(x[1])); d=max((x[2].max() for x in L if len(x[2])),default=0); g=np.unique(np.concatenate([x[1] for x in L])).astype(int); k=T[a].V[g]*100; print('POKE %s through %s (%d covered): worst %d points (frame %d), all frames %d, deepest %.1f mm'%(a,b,CO[a,b].sum(),len(w[1]),w[0],len(g),d*1000))
        if len(g):   # places
            c,n=np.unique((k/8).round().astype(int),axis=0,return_counts=True); print('     places (rest cm x,y,z : points)',[(tuple((c[j]*8).tolist()),int(n[j])) for j in np.argsort(-n)[:7]])
if __name__=='__main__': main(*sys.argv[1:4])
