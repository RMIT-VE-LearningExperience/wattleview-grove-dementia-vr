"""headfix.py WHO TEMPLATE: finds a head that does not sit on its body in the base file (same topology as the template man), lifts it and heals the edge ring. Writes work/WHO.npz again (HV,BV). The *_base.blend stays as it is."""
import sys; import numpy as np, collections; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix
import os; H=os.path.dirname(os.path.abspath(__file__)); w,t=sys.argv[1:3]; d=dict(np.load(f'{H}/work/{w}.npz')); r=np.load(f'{H}/work/{t}.npz')
if 'headfix' in d: print('Q headfix: already done',d['headfix']); sys.exit()
def rings(q): # welded border of body and head, and the first ring behind it on each side
    BV,HV=q['BV'],q['HV']; hu=np.unique(q['HF']); dd,j=cKDTree(BV).query(HV[hu]); bh=hu[dd<1e-5]; return bh
same=len(d['BV'])==len(r['BV']) and len(d['HV'])==len(r['HV']) and (d['HF']==r['HF']).all() and (d['BF']==r['BF']).all()
if not same: print('Q headfix: other topology than the template, not checked'); sys.exit()
bh=rings(r); bb=cKDTree(r['BV']).query(r['HV'][bh])[1]; bodyset=np.unique(np.concatenate([np.where(np.linalg.norm(r['BV']-r['BV'][i],axis=1)<1e-5)[0] for i in bb])); headset=bh
def ring(F,s): m=np.isin(F,s).any(1); return np.setdiff1d(np.unique(F[m]),s)
rb,rh=ring(r['BF'],bodyset),ring(r['HF'],headset); X=lambda q:q['head'][list(q['bones']).index('head')]; k=X(d)[2]/X(r)[2]
j=cKDTree(r['BV'][rb]).query(r['HV'][rh])[1]; off=lambda q:q['HV'][rh]-q['BV'][rb[j]]; D=np.median(off(r)*k-off(d),axis=0); print('Q headfix',w,'head is off by mm',(-D*1000).round(1),'edge ring points',len(bh))
if np.linalg.norm(D)<.003: print('Q headfix: the head is good'); sys.exit()
HV=d['HV'].copy(); inner=np.ones(len(HV),bool); inner[headset]=False; HV[inner]+=D; BV=d['BV'].copy()
# edge ring: the template position relative to its neighbours on both sides
nb=rb[cKDTree(r['BV'][rb]).query(r['HV'][headset],4)[1]]; nh=rh[cKDTree(r['HV'][rh]).query(r['HV'][headset],4)[1]]
new=.5*(BV[nb].mean(1)+k*(r['HV'][headset]-r['BV'][nb].mean(1)))+.5*(HV[nh].mean(1)+k*(r['HV'][headset]-r['HV'][nh].mean(1))); jb=cKDTree(r['HV'][headset]).query(r['BV'][bodyset])[1]
print('Q headfix: ring moved mm median %.1f'%(np.median(np.linalg.norm(new-HV[headset],axis=1))*1000)); HV[headset]=new; BV[bodyset]=new[jb]; d['HV'],d['BV'],d['headfix']=HV,BV,D; np.savez_compressed(f'{H}/work/{w}.npz',**d)
