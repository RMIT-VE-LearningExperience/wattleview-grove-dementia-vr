import json,sys,numpy as np
G='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3g/'
J='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3j/'
H='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3h/'
import os; _c=os.getcwd(); os.chdir(G); sys.path.insert(0,G); from fk import fk,qmul,qinv,qrot,aa,PAR; os.chdir(_c)
def mat(t):
    x,y,z,qx,qy,qz,qw,sx,sy,sz=t
    R=np.array([[1-2*(qy*qy+qz*qz),2*(qx*qy-qz*qw),2*(qx*qz+qy*qw)],[2*(qx*qy+qz*qw),1-2*(qx*qx+qz*qz),2*(qy*qz-qx*qw)],[2*(qx*qz-qy*qw),2*(qy*qz+qx*qw),1-2*(qx*qx+qy*qy)]])
    M=np.eye(4); M[:3,:3]=R*np.array([sx,sy,sz]); M[:3,3]=[x,y,z]; return M
D=json.load(open(J+'bt.json'))
KN=json.load(open(H+'keys_v3i.json'))['names']; KEYS=np.load(H+'keys_v3i.npy')
_lc={b.lower():b for b in D['Body_pose']}; KN=[_lc.get(n.lower(),n) for n in KN]
def loc_of(k): return {n:KEYS[k,j].copy() for j,n in enumerate(KN)}
def csmats(lo):
    c=fk(lo); return {n:mat(np.r_[p,q,s]) for n,(p,q,s) in c.items()}
# face-only bone -> body bone it follows (from leader dump)
Cw=np.linalg.inv(mat(D['Body_comp']))
def dl(k,b): return Cw@mat(D[k+'_pose'][b])@np.linalg.inv(mat(D[k+'_ref'][b]))
body=set(D['Body_pose'])
FOLLOW={}
bd={b:dl('Body',b) for b in body if b in D['Face_pose']}
for b in D['Face_pose']:
    if b in body: continue
    Mb=dl('Face',b); FOLLOW[b]=min(bd,key=lambda c:np.abs(Mb-bd[c]).max())
def load_mesh(k):
    S=json.load(open(J+'skw_%s.json'%k.lower())); bl=S['bones']
    X=np.array([v[1] for v in S['v']]); W=np.zeros((len(X),len(bl)))
    for j,(i,p,w) in enumerate(S['v']):
        for bi,ww in w:
            if ww>0: W[j,bi]+=ww
    Rinv=np.stack([np.linalg.inv(mat(D[k+'_ref'][b])) for b in bl])
    return dict(X=X,W=W,bl=bl,Rinv=Rinv,idx=[i for i,p,w in S['v']])
MS={k:load_mesh(k) for k in ('Face','Body')}
def res(b,CS):
    while b not in CS:
        b=FOLLOW[b] if b in FOLLOW else PAR[b]
    return b
def skin(k,CS):
    m=MS[k]; M=[]
    for j,b in enumerate(m['bl']):
        f=res(b,CS); M.append(CS[f]@np.linalg.inv(mat(D[k+'_ref'][f])) if f!=b else CS[b]@m['Rinv'][j])
    M=np.stack(M); A=(m['W']@M.reshape(len(M),16)).reshape(-1,4,4)
    return np.einsum('nij,nj->ni',A,np.c_[m['X'],np.ones(len(m['X']))])[:,:3]
if __name__=='__main__':
    lo=loc_of(150); CS=csmats(lo)
    # compare to editor
    for b in ('neck_01','head','clavicle_l'):
        e=(Cw@mat(D['Body_pose'][b]))[:3,3]; print(b,'model',CS[b][:3,3].round(2),'editor',e.round(2))
    from collections import Counter; print(Counter(FOLLOW.values()).most_common(12))
    F=skin('Face',CS); B=skin('Body',CS)
    # validate vs prof2 output (editor-pose LBS, local)
    F0=np.load(J+'F_f150.npy'); B0=np.load(J+'B_f150.npy')
    print('face max diff vs editor LBS',np.abs(F-F0).max(),'body',np.abs(B-B0).max())
# helper bones: editor-driven; take their local (rel. parent) from the editor f150 dump
_CE={b:Cw@mat(D['Body_pose'][b]) for b in D['Body_pose']}
HELP={}
def csmats_fix(lo):
    CS=csmats(lo)
    for b in HELPERS: CS[b]=CS[PAR[b]]@HELP[b]
    return CS
_CS150=csmats({n:KEYS[150,j].copy() for j,n in enumerate(KN)})
HELPERS=[b for b in _CS150 if b in _CE and np.abs(_CS150[b][:3,3]-_CE[b][:3,3]).max()>0.05]
# order parents first
HELPERS.sort(key=lambda b:(lambda f:f(f,b))(lambda f,x:0 if x not in PAR or PAR[x] is None else 1+f(f,PAR[x])))
for b in HELPERS: HELP[b]=np.linalg.inv(_CE[PAR[b]])@_CE[b]
# exact editor-based pose: locals from editor dump, with edits applied
_order=sorted(_CE,key=lambda b:(lambda f:f(f,b))(lambda f,x:0 if PAR.get(x) in (None,'None') or PAR.get(x) not in _CE else 1+f(f,PAR[x])))
LOC0={b:(np.linalg.inv(_CE[PAR[b]])@_CE[b] if PAR.get(b) in _CE else _CE[b]) for b in _CE}
def pose_edit(edits):
    """edits: {bone: 4x4 local matrix multiplier applied as LOC0@E (rotation about own pivot)}"""
    CS={}
    for b in _order:
        L=LOC0[b]@edits[b] if b in edits else LOC0[b]
        CS[b]=CS[PAR[b]]@L if PAR.get(b) in _CE else L
    return CS
