exec(open("meas.py").read().split(chr(10)+"if MAIN_:")[0])
exec(open("sil.py").read().split(chr(10)+"if MAIN_:")[0].split(chr(10),1)[1])
def m2rv(R):
    a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
    if a<1e-9: return np.zeros(3)
    return a*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(a))
def rv2m(v):
    a=np.linalg.norm(v)
    if a<1e-12: return np.eye(3)
    k=v/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def R3(M): R=M[:3,:3]; return R/np.linalg.norm(R,axis=0)
def E4(R): E=np.eye(4); E[:3,:3]=R; return E
def rotto(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; s=np.linalg.norm(v)
    if s<1e-9: return np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K*((1-c)/s**2)
def Lref(b): return np.linalg.inv(mat(D['Body_ref'][PAR[b]]))@mat(D['Body_ref'][b])
CS0=pose_edit({})
def plan(alpha=1.0, bones=('spine_05','neck_01'), keephead=True, headpos_w=1.0):
    ed={}
    for b in bones:
        Rl=R3(LOC0[b]); Rr=R3(Lref(b))
        # E such that R3(LOC0@E)=slerp toward ref by alpha
        Ef=Rl.T@Rr
        ed[b]=E4(rv2m(alpha*m2rv(Ef)))
    CS=pose_edit(ed)
    # neck_02: rotate so the neck_02->head vector points at the original head pos (weight headpos_w)
    p2=CS['neck_02'][:3,3]; v_now=CS['head'][:3,3]-p2; v_tgt=CS0['head'][:3,3]-p2
    Rw=rv2m(headpos_w*m2rv(rotto(v_now,v_tgt)))
    Rn2=R3(CS['neck_02']); ed['neck_02']=E4(Rn2.T@Rw@Rn2)
    CS=pose_edit(ed)
    if keephead:
        Rh=R3(CS['head']); Rt=R3(CS0['head']); ed['head']=E4(Rh.T@Rt)
    return ed,pose_edit(ed)
def evalc(CS,tag):
    X=np.vstack([skin('Face',CS),skin('Body',CS)]); nz=CS['neck_01'][2,3]
    zs,y=sil(X,nz-4,nz+10); zc,a=corner(zs,y)
    dy=np.diff(y); i=np.argmin(dy) if False else np.argmax(np.abs(dy))
    print(tag,'head d=%.2f'%np.linalg.norm(CS['head'][:3,3]-CS0['head'][:3,3]),'max|turn| %.0f at z-n1 %.1f'%(np.abs(a).max(),zc[np.argmax(np.abs(a))]-nz),'max step %.2f'%np.abs(dy).max())
    print('  y:',' '.join('%5.1f'%v for v in y))
    return X
if MAIN_:
    evalc(CS0,'v3i')
    for al in (1.0,):
        for hp in (1.0,0.5):
            ed,CS=plan(al,headpos_w=hp); evalc(CS,'B2 a%.1f hp%.1f'%(al,hp))
    ed,CS=plan(1.0,bones=('spine_05','neck_01','spine_04')); evalc(CS,'B2+s4')
