# N3 in-pose measure. cwd = .../v3/j. args: pose:actor:resttag ...  (pose bones from n3/bt_<pose>_<actor>.json, rest verts from n2/<resttag>_*)
import json, numpy as np, sys
_K='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
exec(open(_K+'n2m.py').read().split("\nif __name__")[0])
X0={k:MS[k]['X'].copy() for k in ('Face','Body')}
def skin_full(k,P,J):
    """LBS with the live component pose: M_b = inv(comp) @ pose_b @ inv(ref_b); weights from MS (R3 topology)."""
    m=MS[k]; Cw=np.linalg.inv(mat(P[k+'_comp']))
    M=np.stack([Cw@mat(P[k+'_pose'][b])@np.linalg.inv(mat(J[k+'_ref'][b])) for b in m['bl']])
    A=(m['W']@M.reshape(len(M),16)).reshape(-1,4,4)
    return np.einsum('nij,nj->ni',A,np.c_[m['X'],np.ones(len(m['X']))])[:,:3]
def run_pose(pose,actor,rest):
    F,B,J=load(rest)
    P=json.load(open(_K+'n3/bt_%s_%s.json'%(pose,actor)))
    MS['Face']['X']=F[IF]; MS['Body']['X']=B[IB]
    D['Face_ref']=J['Face_ref']; D['Body_ref']=J['Body_ref']
    Cw=np.linalg.inv(mat(P['Body_comp']))
    CS={b:Cw@mat(P['Body_pose'][b]) for b in P['Body_pose']}
    Fs=skin_full('Face',P,J); Bs=skin_full('Body',P,J)
    R,Xt=measure(CS,Fs,Bs)
    R['C7_pct']=(R['C7_z']-(Bs[:,2].min()))/R['stature']*100 if False else R['C7_pct']
    V=np.vstack([Fs,Bs]); Pp=prof(CS,V); m,i,r=bump(Pp,12,32); R['bump']=m; R['rmin']=r
    R['head_scale']=float(np.linalg.norm(np.linalg.inv(CS['neck_02'])@CS['head'],axis=0)[:3].mean())
    R['seam_max']=np.linalg.norm(Fs[PR[0]]-Bs[PR[1]],axis=1).max()
    R['seam_mean']=np.linalg.norm(Fs[PR[0]]-Bs[PR[1]],axis=1).mean()
    R.update(midgirth(CS,Fs,Bs,R))
    for k in ('Face','Body'): MS[k]['X']=X0[k]
    D['Face_ref']=D0F; D['Body_ref']=D0B
    return R,Pp
KEYS3=['bump','rmin','chin_pit','head_scale','stature','shoulder_dz','acr_pct','C7_pct','girth','mid_w','CVA','tragus_fwd_acr','trap_dev_l','trap_dev_r','seam_max','seam_mean']
if __name__=='__main__':
    PRO={}
    for a in sys.argv[1:]:
        pose,actor,rest=a.split(':')
        R,Pp=run_pose(pose,actor,rest); PRO[a]=Pp
        print('%-5s %-6s '%(pose,actor)+' '.join('%s %.2f'%(k,R[k]) for k in KEYS3 if k in R))
    np.save(_K+'n3/profiles.npy',PRO,allow_pickle=True)
