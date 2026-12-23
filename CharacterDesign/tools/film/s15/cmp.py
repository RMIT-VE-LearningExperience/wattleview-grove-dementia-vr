import json,numpy as np
R='/path/to/CharacterDesign/'; L=json.load(open('/tmp/s15/live.json')); P=dict(zip(L['N'],L['D']['a'])); B=json.load(open(R+'motion/data/board_David4.json')); print('B',B['C'][90],B['Q'][90]); J=json.load(open(R+'motion/data/take_David4.json'))
z=np.load(R+'Saved/star15/David4.npz',allow_pickle=True); print({k:z[k].shape for k in z.files})
for n in('pelvis','spine_05','hand_l','hand_r','middle_01_l'): print(n,np.round(P[n],3))
N=list(z['N']); print('--- calculated / Unreal, cm')
for n in('pelvis','spine_05','upperarm_l','lowerarm_l','hand_l','middle_01_l','middle_03_l','thumb_03_l','hand_r','middle_03_r','thumb_03_r'): i=N.index(n); print(n,np.round(z['P'][90,i],2),np.round(P[n][:3],2),'dq',round(abs(np.dot(z['G'][90,i],P[n][3:])),4))
