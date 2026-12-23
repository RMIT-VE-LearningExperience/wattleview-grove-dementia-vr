"""real.py WHO : puts the real skin and the real idle pose from Unreal (work/WHO_real.json of realdump.py) into work/WHO.npz: BV, HV (rest), poseR, poseT (global change of each bone, pelvis stays in its place)"""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as Ro
H=os.path.dirname(os.path.abspath(__file__)); w=sys.argv[1]; d=dict(np.load(f'{H}/work/{w}.npz')); r=json.load(open(f'{H}/work/{w}_real.json')); S=np.diag([1,-1,1.]); P=lambda a:np.array(a,float)*[.01,-.01,.01]
BV,HV,PV=P(r['BV']),P(r['HV']),P(r['PV']); BT=np.array(r['BT']); HT=np.array(r['HT'])[np.array(r['HM'])==0]
def remap(F,T,U,old):
    best=None
    for sh in([0,1,2],[2,1,0],[0,2,1],[1,0,2],[1,2,0],[2,0,1]):
        e=np.median(np.linalg.norm(old[F]-U[T[:,sh]],axis=2)); best=min(best,(e,sh)) if best else (e,sh)
    new=old.copy(); new[F.ravel()]=U[T[:,best[1]].ravel()]; ch=np.linalg.norm(new[F]-U[T[:,best[1]]],axis=2).max(); print('Q',w,'corner order',best,'worst mm',round(ch*1000,2),'change of the points mm median %.1f max %.1f'%(np.median(np.linalg.norm(new-old,axis=1))*1000,np.linalg.norm(new-old,axis=1).max()*1000)); return new,best[1]
from scipy.spatial import cKDTree
da,jb=cKDTree(BV).query(d['BV']); print('Q',w,'body points: distance to the real skin mm median %.2f 99%% %.2f max %.1f'%(np.median(da)*1000,np.percentile(da,99)*1000,da.max()*1000)); d['BV']=BV[jb]; d['HV'],_=remap(d['HF'],HT,HV,d['HV'])
bn=[str(b) for b in d['bones']]; X=d['head'].copy(); R=np.zeros((len(bn),3,3)); W=np.zeros((len(bn),3)); er=[]
for i,b in enumerate(bn):
    q=r['rest'].get(b); 
    if q is None: R[i]=np.eye(3); W[i]=X[i]; print('Q no bone',b); continue
    p=r['pose'][b]; R[i]=S@(Ro.from_quat(p[3:]).as_matrix()@Ro.from_quat(q[3:]).as_matrix().T)@S; x0=P(q[:3]); er.append(np.linalg.norm(x0-X[i])); d['head'][i]=x0; W[i]=P(p[:3])
sh_=W[bn.index('pelvis')]-d['head'][bn.index('pelvis')]; W=W-sh_; d['poseR'],d['poseW'],d['shift']=R,W,sh_; print('Q joints: worst difference mm',round(max(er)*1000,1),'pelvis shift',sh_.round(3))
d['headfix']=np.zeros(3); np.savez_compressed(f'{H}/work/{w}.npz',**d)
# test: skin with these bones against the skin of Unreal
T=W-np.einsum('nij,nj->ni',R,d['head']); M=np.einsum('vb,bij->vij',d['BW'],R); V=np.einsum('vij,vj->vi',M,d['BV'])+d['BW']@T; pv=(PV-sh_)[jb]; e=np.linalg.norm(V-pv,axis=1)*1000; print('Q posed skin against Unreal mm: median %.1f 95%% %.1f max %.1f'%(np.median(e),np.percentile(e,95),e.max()))
