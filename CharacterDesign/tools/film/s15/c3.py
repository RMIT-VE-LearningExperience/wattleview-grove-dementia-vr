import json,numpy as np
R='/path/to/CharacterDesign/'; J=json.load(open(R+'motion/data/take_David4.json')); L=json.load(open('/tmp/s15/live.json')); i=L['N'].index('pelvis'); g=L['N'].index('foot_l'); b=L['N'].index('ball_l')
for f,P in L['D'].items(): t=np.array(J['bones']['pelvis'][int(f)][:3]); print(f,'live-take',np.round(np.array(P[i][:3])-t,3),'foot',np.round(P[g][:3],2),'ball',np.round(P[b][:3],2))
