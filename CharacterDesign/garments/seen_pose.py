"""seen_pose.py KEY POSED.npz OUT.npz [frames 30,120,...] : all meshes in the poses of the take + the mark of skin that must stay covered (for seen.py)"""
from poke import *
def go(key,npz,out,frames='30,75,120,165,210,240,300'):
    D=np.load(ROOT+f'Saved/star15/drape/{key}.npz',allow_pickle=True); N=np.load(npz,allow_pickle=True); names=sorted({k.split('.')[0] for k in D.files if k.endswith('.V')}); O={}; T=None
    for f in map(int,frames.split(',')):
        sk=Skel(key,KEYS[key],f,quiet=True)
        if T is None:
            T={n:Part(D,n,sk) for n in names}; neck(T['FaceHead'],T['Body'],sk); AR={n:armness(T[n],sk) for n in names}
            for a in ('Body','FaceHead','Maria_Blouse','Enzo_Shirt','Enzo_Trousers','Trousers'):
                if a not in T: continue
                c=np.zeros(len(T[a].V),bool)
                for x,b in PAIR[key]:
                    if x!=a: continue
                    m=big(T[b]); Fb=T[b].F[m[T[b].F].all(1)]; bd=np.isin(np.arange(len(T[b].V)),border(Fb)); cv=cover(T[a],T[b],Fb,bd,AR[a],AR[b]); e=cKDTree(T[b].V[bd]).query(T[a].V)[0]; c|=cv&(e>(.022 if a in('Body','FaceHead') else .05))
                O[a+'.cov']=c&(T[a].V[:,2]<max(T[b].V[big(T[b])][:,2].max() for x,b in PAIR[key] if x==a)-.012)
            for n in names: T[n].V=N[n+'.V']*MY if n+'.V' in N.files else T[n].V; O[n+'.F']=T[n].F
        M=sk.mats(1.)
        for n in names: O[f'{n}.P{f}']=T[n].pose(M)*MY
    h=ROOT+f'Saved/star15/drape/{key}_hid.npz'
    if os.path.exists(h):   # skin that the mask hides in Unreal is not there
        H=np.load(h)
        for a in ('Body','FaceHead'): O[a+'.F']=O[a+'.F'][~H[a][O[a+'.F']].all(1)]
    O['frames']=np.array(list(map(int,frames.split(',')))); np.savez(out,**O)
if __name__=='__main__': go(*sys.argv[1:])
