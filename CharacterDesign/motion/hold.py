"""hold.py (plain Python): both hands of a person hold a flat board that has its own path. path -> wrist -> arm. The hands are fixed to the board (grip.py), the arms follow, the elbow hangs."""
from grip import *
def fr3(A,B): A=unit(A); B=unit(B-A*(A*B).sum(-1,keepdims=True)); return np.stack([A,B,np.cross(A,B)],-1)
def mqa(M): return qn(RR.from_matrix(M).as_quat())
def cont(Q):
    for f in range(1,len(Q)): Q[f]=np.where((Q[f]*Q[f-1]).sum(-1,keepdims=True)<0,-Q[f],Q[f])
    return Q
def arms(r,C,BQ,grips,w=None):
    """r Rig; C (n,3), BQ (n,4) path of the board; grips {k: solve()}; w (n) 0..1 share of the hold (1 = full)"""
    P,G=r.fk(); ix=r.ix; info={}
    for k,g in grips.items():
        u,l,h=(ix[x+k] for x in('upperarm_','lowerarm_','hand_')); S=P[:,u]; a=np.linalg.norm(P[0,l]-P[0,u]); b=np.linalg.norm(P[0,h]-P[0,l]); W=C+qr(BQ,np.broadcast_to(g['w'],C.shape)); Qh=qn(qm(BQ,np.broadcast_to(g['q'],BQ.shape))); reach=np.linalg.norm(W-S,axis=1).max()/(a+b); E=elbow(S,W,a,b,np.full(len(S),g['sw']),k)
        E0,H0=P[:,l],P[:,h]; n0=np.cross(E0-S,H0-E0); n1=np.cross(E-S,W-E); gu=qm(mqa(fr3(E-S,n1)@np.swapaxes(fr3(E0-S,n0),1,2)),G[:,u]); gl=qm(mqa(fr3(W-E,n1)@np.swapaxes(fr3(H0-E0,n0),1,2)),G[:,l]); H=g['H']; fl,dv=wrist_angles(E,W,Qh,H); info[k]=dict(bend=(fl.min(),fl.max()),side=(dv.min(),dv.max()),reach=reach)
        c=r.par[u]; r.Q[:,u]=cont(qn(qm(qi(G[:,c]),gu))); r.Q[:,l]=cont(qn(qm(qi(gu),gl))); r.Q[:,h]=cont(qn(qm(qi(gl),Qh))); B=H.bends(g['x'])
        for n,i in H.ix.items():
            if n=='hand_'+k or n not in ix: continue
            q=H.loc[i]; q=qm(q,B[n]) if n in B else q; r.Q[:,ix[n]]=qn(q)
    return info
