import json,numpy as np
R='/path/to/CharacterDesign/'; J=json.load(open(R+'motion/data/take_David4.json')); S=json.load(open(R+'motion/data/David_R2_skel.json')); L=json.load(open('/tmp/s15/live.json')); P=dict(zip(L['N'],L['D']['a'])); z=np.load(R+'Saved/star15/David4.npz'); N=list(z['N'])
print(S.keys()); 
for b in('root','pelvis','spine_01','foot_l','ball_l'):
    print(b,'take',np.round(J['bones'][b][90],3) if b in J['bones'] else None,'calc',z['P'][90,N.index(b)].round(2),'live',np.round(P[b][:3],2) if b in P else None)
