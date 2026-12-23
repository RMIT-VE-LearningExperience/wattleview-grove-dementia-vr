import numpy as np
def prof(f,front=1):
    d=np.load(f,allow_pickle=True); P=d['David_Polo.P'];V=d['David_Polo.V']; m=abs(V[:,0])<.19
    print(f[-9:], 'y range',P[:,1].min().round(2),P[:,1].max().round(2))
    for z in np.arange(1.04,1.34,.02):
        k=m&(abs(P[:,2]-z)<.012); print('%.2f'%z,'minx %.3f maxx %.3f n%d'%(P[k,0].min(),P[k,0].max(),k.sum()),end=' | ')
    print()
prof('Saved/star15/drape/pd24.npz')
