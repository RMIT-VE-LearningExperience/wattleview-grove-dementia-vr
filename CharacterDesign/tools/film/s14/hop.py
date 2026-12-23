import sys,json,numpy as np; sys.path.insert(0,'motion'); from act import *; import retarget as X
z=np.load('/tmp/s14/Maria823.npz'); ix={str(n):i for i,n in enumerate(z['N'])}; P=z['P']; c=X.join([('old_walkstop',.05,9.4,1.),('old_stand',2.,8.5,1.,1.2)]); t=np.arange(len(P))/30
pz=P[:,ix['pelvis'],2]; hz=P[:,ix['head'],2]; fl,fr=P[:,ix['foot_l']],P[:,ix['foot_r']]; w=slice(30,200)
print('Maria forward speed cm/s',np.round(np.linalg.norm(np.diff(P[::15,ix['pelvis'],:2],axis=0),axis=1)*2)[:18])
print('pelvis height every .1 s',pz[30:200:3].round(1)); 
hi=lambda x:x-X.smooth(x[:,None],12)[:,0]
for n,x in(('pelvis',pz),('head',hz)): print(n,'range %.1f cm, fast part range %.2f cm'%(np.ptp(x[w]),np.ptp(hi(x)[w])))
s=lambda x:np.linalg.norm(np.diff(x[:,:2],axis=0),axis=1)*30
sl,sr=s(fl),s(fr); zl,zr=fl[1:,2]-fl[:,2].min(),fr[1:,2]-fr[:,2].min(); both=(zl>2)&(zr>2); still=np.minimum(sl,sr)
print('both ankles raised > 2 cm: %d frames of %d'%(both[w].sum(),170)); print('speed of the slower foot, median/90 %%: %.0f %.0f cm/s'%tuple(np.percentile(still[w],(50,90)))); print('ankle height L',zl[30:200:4].round(1)); print('ankle height R',zr[30:200:4].round(1))
Q=c.P; a,b=Q[:,c.ix['L Foot']],Q[:,c.ix['R Foot']]; print('RECORDING slower foot',np.percentile(np.minimum(s(a),s(b))[w],(50,90)).round(),'ankle range',np.ptp(a[w][:,2]).round(1),np.ptp(b[w][:,2]).round(1),'pelvis range %.1f'%np.ptp(Q[w][:,c.ix['Pelvis'],2]),'step length max %.0f'%np.abs((a-b)[w][:,1]).max()); print('ours step length max %.0f'%np.abs((fl-fr)[w][:,1]).max())
d=lambda k,s_:(lambda a,f,sd:np.degrees(np.arctan2(-(a*sd).sum(1),(a*f).sum(1))))(unit(P[:,ix['hand_'+k]]-P[:,ix['lowerarm_'+k]]),unit(P[:,ix['middle_01_'+k]]-P[:,ix['hand_'+k]]),unit(P[:,ix['index_01_'+k]]-P[:,ix['pinky_01_'+k]]))
for k in 'lr': print('Maria wrist to the little finger/thumb',k,np.percentile(d(k,1),(5,50,95)).round())
