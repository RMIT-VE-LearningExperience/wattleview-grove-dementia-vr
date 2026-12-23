import numpy as np
D=np.load('Saved/star15/drape/maria.npz',allow_pickle=True)
for f in('pm7','pm8'):
    N=np.load(f'/tmp/s15/{f}.npz',allow_pickle=True); V=D['Maria_Cardigan.V']; q=np.nonzero(D['Maria_Cardigan.isl']==8494)[0]; s=-1 if V[q,1].mean()<0 else 1; d=(N['Maria_Cardigan.V']-(V*[1,1,1] if abs(N['Maria_Cardigan.V']-V).mean()<abs(N['Maria_Cardigan.V']-V*[1,-1,1]).mean() else V*[1,-1,1]))[q]; Vq=V[q]
    print(f)
    for z in np.arange(1.15,1.29,.01):
        k=(Vq[:,0]>.01)&(abs(Vq[:,2]-z)<.005)&(abs(Vq[:,1])>.03); print(' %.2f'%z,k.sum(),np.round(d[k].mean(0)*1000,1),np.round(d[k].std(0)*1000,1))
