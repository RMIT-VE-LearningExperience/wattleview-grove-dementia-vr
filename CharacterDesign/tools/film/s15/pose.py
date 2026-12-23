import numpy as np,sys
d=np.load('Saved/star15/%s.npz'%sys.argv[1]); N=list(d['N']); P=d['P']
for f in (90,200,270):
    print(f,' '.join('%s y%.0f z%.0f |'%(b,P[f,N.index(b),1],P[f,N.index(b),2]) for b in('foot_l','ball_l','calf_l','thigh_l','pelvis','spine_01','spine_03','spine_05','neck_01','head','upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r')))
