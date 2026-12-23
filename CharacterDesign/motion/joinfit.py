"""joinfit.py NAME T0 T1 GAP N : solves data/join_NAME.json (angle that brings the forearms together, over time) so that the nearest finger bones of the two hands are GAP cm apart from T1 on; 0 before T0"""
import sys,json,subprocess,numpy as np; from scipy.ndimage import gaussian_filter1d as gf
H='/path/to/CharacterDesign/motion/'; n=sys.argv[1]; T0,T1,GAP=map(float,sys.argv[2:5]); F=H+f'data/join_{n}.json'
def gap():
    z=np.load(f'/tmp/perf_{n}2.npz'); N=[str(x) for x in z['N']]; P=z['P']; L,R=([N.index(f'{q}_0{j}_{s}') for q in('index','middle','ring','pinky','thumb') for j in(1,2,3)] for s in 'lr')
    def ends(Q):   # joints, middle points and the finger ends
        o=[]
        for q in range(5): a,b,c=(Q[:,q*3+j] for j in range(3)); d=c+(c-b)*.9; o+=[a,(a+b)/2,b,(b+c)/2,c,(c+d)/2,d]
        return np.stack(o,1)
    A,B=ends(P[:,L]),ends(P[:,R]); D=np.linalg.norm(A[:,:,None]-B[:,None],axis=-1); ax=P[:,N.index('upperarm_l')]-P[:,N.index('upperarm_r')]; ax/=np.linalg.norm(ax,axis=1)[:,None]
    cross=((A.mean(1)-B.mean(1))*ax).sum(1); return D.min((1,2)),cross,0
nf=len(np.load(f'/tmp/perf_{n}2.npz')['P']); t=np.arange(nf)/30.; e=np.clip((t-T0)/(T1-T0),0,1); e=e*e*(3-2*e); a=np.interp(t,*json.load(open(F)))
for it in range(int(sys.argv[5])):
    json.dump([t.tolist(),a.tolist()],open(F,'w')); subprocess.run([sys.executable,H+'perf.py',n,n+'2'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    g,cr,_=gap(); m=t>=T1; er=g-GAP; print(it,'gap %.1f..%.1f mean %.2f angle %.0f..%.0f centre distance %.0f..%.0f'%(g[m].min(),g[m].max(),g[m].mean(),a[m].min(),a[m].max(),cr[m].min(),cr[m].max()),flush=True)
    st=np.degrees(np.clip(er,-2,8)/48.)*.8; st=np.where(m,st,np.interp(T1+.02,t,st)*e); a=np.maximum(gf(a+st,3),-8)*np.where(t<T0,0,1)
