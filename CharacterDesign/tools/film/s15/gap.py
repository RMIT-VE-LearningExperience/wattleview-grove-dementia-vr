import numpy as np
z=np.load('/path/to/CharacterDesign/Saved/star15/David6.npz',allow_pickle=True); N=list(z['N']);P=z['P']
i=N.index
for f in (30,90,150,210,270): print(f,'hand x %.1f y %.1f z %.1f  thigh-line x %.1f  elbow x %.1f'%(*P[f,i('middle_01_r')],np.interp(P[f,i('hand_r'),2],[P[f,i('calf_r'),2],P[f,i('thigh_r'),2]],[P[f,i('calf_r'),0],P[f,i('thigh_r'),0]]),P[f,i('lowerarm_r'),0]))
h=P[:,i('head')]; e=P[:,i('neck_01')]; print('n',len(P))
