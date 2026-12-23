import sys,numpy as np; sys.path.insert(0,'motion'); from act import *
r=Rig('motion/data/Gardener_skel.json','motion/data/idle_all.json'); P,G=r.fk(); now=r.S['now']
f=150; e=[(np.linalg.norm(P[f,i]-now[n][:3]),n) for i,n in enumerate(r.N)]; e.sort(); print('FK error at 30 s, cm: median %.2f'%np.median([x for x,_ in e]),'worst',[(n,round(x,2)) for x,n in e[-4:]],'hand_r',dict((n,round(x,2)) for x,n in e)['hand_r'],dict((n,round(x,2)) for x,n in e)['head'])
h=r.ix['head']; f0=qr(qi(G[8,h]),np.array([0,1,0.])); d=qr(G[:,h],f0); yaw=np.degrees(np.arctan2(d[:,0],d[:,1])); pit=np.degrees(np.arcsin(d[:,2]))
c=json.load(open('motion/data/idle_face.json'))['D']; print(sorted(c)[:90]); bl=[n for n in c if 'blink' in n.lower()]; t,v=map(np.array,c[bl[0]]); on=np.where((v[1:]>.5)&(v[:-1]<=.5))[0]; print('blinks at',np.round(t[on],1))
g=lambda k:next(np.interp(r.t,*c[n]) for n in c if k in n.lower())
print('t  yaw pitch pelvis-x  lookL lookR lookU lookD')
for i in range(0,226,5): print('%4.0f %5.0f %5.0f %5.1f  %s'%(r.t[i],yaw[i],pit[i],P[i,r.ix['pelvis'],0],' '.join('%.2f'%g(k)[i] for k in('lookleftl','lookrightl','lookupl','lookdownl'))))
h=json.load(open('motion/data/happy.json'))['D']; print({n:round(v[1][0],2) for n,v in h.items() if v[1] and abs(v[1][0])>.05})
