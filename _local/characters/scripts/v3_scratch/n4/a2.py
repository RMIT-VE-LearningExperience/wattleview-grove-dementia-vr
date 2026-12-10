import sys
_K='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
exec(open(_K+'n3m.py').read().split("\nif __name__")[0])
import numpy as np, json
for actor,rest in (('R3','base'),('R3N','D_s')):
    try: F,B,Jr=load(rest)
    except Exception as e: print('load fail',rest,e); continue
    P=json.load(open(_K+'n3/bt_v3k_%s.json'%actor))
    MS['Face']['X']=F[IF]; MS['Body']['X']=B[IB]
    Fs=skin_full('Face',P,Jr); Bs=skin_full('Body',P,Jr)
    g=np.linalg.norm(Fs[PR[0]]-Bs[PR[1]],axis=1)
    # swap: face pair rows get body weights (bone name map)
    Wf=MS['Face']['W'].copy(); fbl=MS['Face']['bl']; bbl=MS['Body']['bl']; fi={b:i for i,b in enumerate(fbl)}
    W2=Wf.copy()
    for a,b in PR.T:
        W2[a]=0
        for j,bn in enumerate(bbl):
            if MS['Body']['W'][b,j]>0: W2[a,fi[bn]]+=MS['Body']['W'][b,j]
    MS['Face']['W']=W2; Fs2=skin_full('Face',P,Jr); MS['Face']['W']=Wf
    g2=np.linalg.norm(Fs2[PR[0]]-Bs[PR[1]],axis=1)
    X=MS['Face']['X'][PR[0]]
    print(actor,'gap max %.4f mean %.4f | face<-body weights: max %.5f mean %.5f'%(g.max(),g.mean(),g2.max(),g2.mean()))
    o=np.argsort(-g)[:10]
    for i in o: print('   gap %.3f rest pos %s'%(g[i],X[i].round(1)))
    # how do the rest positions of the pair verts spread
    print('   x range',X[:,0].min().round(1),X[:,0].max().round(1),'z',X[:,2].min().round(1),X[:,2].max().round(1))
    np.save('/c/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/n4/gap_%s.npy'.replace('/c/','C:/')%actor,np.c_[X,g])
    MS['Face']['X']=X0['Face']; MS['Body']['X']=X0['Body']
