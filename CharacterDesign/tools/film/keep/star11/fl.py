import sys,json,numpy as np; sys.path.insert(0,'.'); sys.argv=['x']
from tailor import *
J=json.load(open('/tmp/star11/foot.json')); S=json.load(open('../../motion/data/Enzo_skel.json')); print(np.array(S['now']).shape if 'now' in S else '',str(S['now'])[:200], str(S['loc'])[:200])
for who in('enzo','david'):
    b=Body(who); z=np.load('work/%s_Shoes.npz'%who.capitalize(),allow_pickle=True); R=z['R']; bn=[str(x) for x in z['bones']]; W=z['W']; low=b.V[:,2][b.V[:,2]<.05].min()
    print(who,'foot low',low.round(4),{n:b.j(n).round(4).tolist() for n in('foot_l','ball_l')},'sole low',R[:,2].min().round(4))
    part=z['part']; L=R[:,0]>0; so=np.isin(part,['sole','heel'])&L; y=R[so][:,1]; 
    for q in np.linspace(y.min(),y.max(),9): m=so&(abs(R[:,1]-q)<.012); print('  y %.3f sole bottom z %.4f, upper lowest %.4f'%(q,R[m][:,2].min(),R[L&(part!='sole')&(part!='heel')&(abs(R[:,1]-q)<.012)][:,2].min()))
