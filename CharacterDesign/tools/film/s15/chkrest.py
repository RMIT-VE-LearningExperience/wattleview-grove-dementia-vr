import numpy as np,json,sys
sys.path.insert(0,'motion'); from act import *
for d,sk in(('david','David_R2_skel'),('maria','Maria82_R2_skel'),('garden','Gardener_skel')):
    S=json.load(open(f'motion/data/{sk}.json')); G={};
    for n in S['N']:
        l=np.array(S['loc'][n]); p=dict(zip(S['N'],S['par']))[n]
        G[n]=(l[:3],l[3:7]) if p not in G else (G[p][0]+qr(G[p][1],l[:3]),qn(qm(G[p][1],l[3:7])))
    D=np.load(f'Saved/star15/drape/{d}.npz',allow_pickle=True); e=[(np.linalg.norm(G[n][0]-h*[100,-100,100]),n) for n,h in zip(D['bn'],D['bh']) if n in G]; e.sort(); print(d,len(e),'median %.2f max %.2f'%(e[len(e)//2][0],e[-1][0]),e[-3:]); print('  body weights',len(D['Body.wi']),'verts',len(D['Body.V']),'bones',D['Body.g'][:4])
