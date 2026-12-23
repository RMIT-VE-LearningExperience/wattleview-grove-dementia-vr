import sys,json,numpy as np; sys.path.insert(0,'motion'); from act import *; import retarget as X
O=json.load(open('motion/data/take_David3.json')); S=json.load(open('motion/data/David_R2_skel.json'))
for k in 'lr':
    v=np.array(O['bones']['hand_'+k]); r=np.array(S['loc']['hand_'+k]); ax=unit(r[:3]); d=qm(v[:,3:],qi(r[3:])[None]); sw,tw=X.swingtwist(d,ax); print(k,'bend removed (deg)',X.ang(sw)[[90,150,240]].round()); v[:,3:]=qm(tw,r[3:][None]); O['bones']['hand_'+k]=v.tolist()
json.dump(O,open('motion/data/take_TestN.json','w'))
# distance of the fingertips from the clipboard
z=np.load('/tmp/s14/David3.npz'); ix={str(n):i for i,n in enumerate(z['N'])}; J=json.load(open('motion/data/board.json')); f=150; h=ix['hand_l']; c=z['P'][f,h]+qr(z['G'][f,h],np.array(J['loc'])); q=qm(z['G'][f,h],np.array(J['q']))
for k in 'lr':
    for n in('thumb','index','middle','ring','pinky'):
        i=ix[f'{n}_03_{k}']; p=z['P'][f,i]+.8*(z['P'][f,i]-z['P'][f,ix[f'{n}_02_{k}']]); l=qr(qi(q),p-c); e=np.array([max(abs(l[0])-11.5,0),max(abs(l[1])-15.75,0),max(abs(l[2])-.2,0)]); print(k,n,'tip to board %.1f cm'%np.linalg.norm(e),'(side %.1f, along %.1f, height %.1f)'%tuple(l*[1,1,J['up']]))
