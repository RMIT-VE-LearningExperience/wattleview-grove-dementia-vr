import sys; sys.path.insert(0,'.')
import retarget as X,numpy as np; from act import *
np.set_printoptions(precision=2,suppress=True)
c=X.Clip('static__m_invite_sit')
for n in('Pelvis','Head','L UpperArm','L Forearm','L Hand','R Hand','L Finger1','L Finger4','L Finger0','L Thigh','L Foot','L Toe0'): print(n,c.P0[c.ix[n]],c.P[40][c.ix[n]])
r=Rig('data/David_skel.json','data/idle_33.json'); P,G=r.fk(f=0)
for n in('root','pelvis','head','upperarm_l','lowerarm_l','hand_l','hand_r','index_01_l','pinky_01_l','thumb_01_l','thigh_l','foot_l'): print(n,P[0][r.ix[n]])
