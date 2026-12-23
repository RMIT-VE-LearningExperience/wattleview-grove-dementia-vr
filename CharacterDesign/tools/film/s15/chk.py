import sys; sys.path.insert(0,'garments')
import numpy as np
from posedrape import *
N=np.load('/tmp/s15/g3.npz',allow_pickle=True)
print([ (k,N[k].shape) for k in N.files if k.endswith('.P')])
tr=N['Enzo_Trousers.P']; F=N['Enzo_Trousers.F']; Fm=N['Enzo_Trousers.Fm']; print(N['Enzo_Trousers.m'], N['Enzo_Shirt.m'])
# trousers low, body & shoes outside?
def test(V,n,lab,lo,hi,G,GF):
    s=(V[:,2]>lo)&(V[:,2]<hi); i=np.nonzero(s)[0]; pt,nn,f,bc,sd=nearest(V[i],G,GF,rad=.03); b=(f>=0)&(sd>0)
    for q in i[b][:0]: pass
    print(lab,s.sum(),'outside',b.sum(), 'x range',V[i[b]].min(0) if b.any() else '',V[i[b]].max(0) if b.any() else '')
for n in ('Body','Enzo_Shoes'): test(N[n+'.P'],n,n,.06,.25,tr,F)
b=N['Enzo_Shirt.P'];print('shirt z',b[:,2].min(),'trouser top',tr[:,2].max())
