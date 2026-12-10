from ev import *
TRKB=np.where(TRK)[0]; BODY=np.where(TRK|THI)[0]
def mind_x(Ai,Bi,S,thr=4.0,st=1):
    Ai=Ai[::st]; best=1e9; arg=None
    for i in range(0,len(Ai),800):
        a=Ai[i:i+800]
        D=np.sqrt(((S[a][:,None]-S[Bi][None])**2).sum(-1))
        R=np.sqrt(((V[a][:,None]-V[Bi][None])**2).sum(-1))
        D[R<thr]=1e9
        k=D.argmin(); v=D.flat[k]
        if v<best: best=v; arg=(a[k//D.shape[1]],Bi[k%D.shape[1]])
    return best,arg
def ev2(loc,st=2):
    m,cs,S=ev(loc,full=True)
    for s in 'lr':
        m['clr_upperarm_'+s],_=mind_x(np.where(UPA[s])[0],TRKB[::st],S,st=st)
        m['clr_forearm_'+s],_=mind_x(np.where(ARM[s])[0],BODY[::st],S,st=st)
    return m,cs,S
def clr_up_distal(cs,S,s,t0=0.7):
    U=P(cs,'upperarm_'+s); E=P(cs,'lowerarm_'+s); ax=E-U
    idx=np.where(UPA[s])[0]; t=(S[idx]-U)@ax/(ax@ax); sel=idx[t>=t0]
    return mind_x(sel,TRKB,S,thr=0.0)[0]
def ev3(loc,st=2):
    m,cs,S=ev(loc,full=True)
    for s in 'lr':
        m['clr_upperarm_'+s]=clr_up_distal(cs,S,s)
        m['clr_forearm_'+s],_=mind_x(np.where(ARM[s])[0],BODY[::st],S,thr=0.0,st=st)
    return m,cs,S
def front_gap(cs,S,s):
    """front ortho view: per 1 cm z slice from elbow up to 10 cm below shoulder joint,
    gap = arm inner edge - trunk outer edge (lateral). returns min gap and z."""
    f,l=frame(cs); sd=1 if s=='l' else -1
    U=P(cs,'upperarm_'+s); E=P(cs,'lowerarm_'+s)
    A=S[UPA[s]|ARM[s]]; B=S[TRK|THI]
    res=[]
    for z in np.arange(E[2]-8,U[2]-10,1.0):
        a=A[(A[:,2]>=z)&(A[:,2]<z+1)]; b=B[(B[:,2]>=z)&(B[:,2]<z+1)]
        if len(a)==0 or len(b)==0: continue
        res.append(((sd*(a@l)).min()-(sd*(b@l)).max(),z))
    return min(res) if res else (np.nan,np.nan)
