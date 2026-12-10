# N1 isolation: which bone group makes the nape lip. Run with cwd = .../v3/j
import json, numpy as np
exec(open("nm.py").read().replace("if __name__=='__main__':","if False:"))
K_='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
DK=json.load(open(K_+'bt_k150.json'))
CwK=np.linalg.inv(mat(DK['Body_comp']))
BODY=list(DK['Body_pose'])
CSK={b:CwK@mat(DK['Body_pose'][b]) for b in BODY}
CSR={b:mat(D['Body_ref'][b]) for b in BODY}
def par(b):
    p=PAR.get(b); return p if p in CSK else None
order=sorted(BODY,key=lambda b:(lambda f:f(f,b))(lambda f,x:0 if par(x) is None else 1+f(f,par(x))))
def locs(CS): return {b:(np.linalg.inv(CS[par(b)])@CS[b] if par(b) else CS[b]) for b in BODY}
LK=locs(CSK); LR=locs(CSR)
# PP-driven bones: K editor local differs from v3k key local
KK=np.load(K_+'keys_v3k.npy'); KNk=json.load(open(K_+'keys_v3k.json'))['names']
_lc={b.lower():b for b in BODY}; KNk=[_lc.get(n.lower(),n) for n in KNk]
KEYL={n:mat(KK[150,j]) for j,n in enumerate(KNk)}
DRV=[b for b in BODY if b in KEYL and (np.abs(KEYL[b][:3,3]-LK[b][:3,3]).max()>0.02 or np.abs(KEYL[b][:3,:3]-LK[b][:3,:3]).max()>1e-3)]
def desc(b):
    out=[];
    for c in BODY:
        x=c
        while x is not None:
            if x==b: out.append(c); break
            x=par(x)
    return out
GA=['spine_01','spine_02','spine_03','spine_04','spine_05']
GB=['neck_01','neck_02','head']
GD=['clavicle_l','clavicle_r']
GE=[c for s in 'lr' for c in desc('upperarm_'+s) if c not in DRV]
GF=list(DRV)
GG=[b for b in BODY if b not in GA+GB+GD+GE+GF]   # root, pelvis, legs, other
def split_scale(M):
    s=np.linalg.norm(M[:3,:3],axis=0); R=M[:3,:3]/s; return R,s
def build(groups, headrot=True, headscale=True, base='R'):
    """groups: set of group names taken from K; the rest from R (base R) — or inverse if base=='K'."""
    L={}
    for b in BODY:
        g='a' if b in GA else 'b' if b in GB else 'd' if b in GD else 'e' if b in GE else 'f' if b in GF else 'g'
        useK=(g in groups) if base=='R' else (g not in groups)
        L[b]=(LK if useK else LR)[b].copy()
    # head: rotation in b, scale in c
    hb=('b' in groups) if base=='R' else ('b' not in groups)
    hc=('c' in groups) if base=='R' else ('c' not in groups)
    RK,sK=split_scale(LK['head']); RR,sR=split_scale(LR['head'])
    M=np.eye(4); M[:3,:3]=(RK if hb else RR)*(sK if hc else sR); M[:3,3]=(LK if hb else LR)['head'][:3,3]; L['head']=M
    CS={}
    for b in order: CS[b]=CS[par(b)]@L[b] if par(b) else L[b]
    return CS
def skin2(k,CS):
    m=MS[k]; M=[]
    for j,b in enumerate(m['bl']):
        f=b
        while f not in CS: f=FOLLOW[f] if f in FOLLOW else PAR[f]
        M.append(CS[f]@np.linalg.inv(mat(D[k+'_ref'][f])) if f!=b else CS[b]@m['Rinv'][j])
    M=np.stack(M); A=(m['W']@M.reshape(len(M),16)).reshape(-1,4,4)
    return np.einsum('nij,nj->ni',A,np.c_[m['X'],np.ones(len(m['X']))])[:,:3]
def allv(CS): return np.vstack([skin2('Face',CS),skin2('Body',CS)])
Xr=np.vstack([MS['Face']['X'],MS['Body']['X']]); nF=len(MS['Face']['X'])
nzr=CSR['neck_01'][2,3]
# material midline back curve: back-most vertex per 0.5 cm z bin in the REF, z -14..+12 rel neck_01
mid=np.where((np.abs(Xr[:,0])<1.0)&(Xr[:,1]<-1.0))[0]
CUR=[]
for z in np.arange(-14,12.01,0.5):
    s=mid[np.abs(Xr[mid,2]-nzr-z)<0.25]
    if len(s): CUR.append(s[Xr[s,1].argmin()])
CUR=np.array(CUR)
def lat_u(CS):
    u=CS['upperarm_l'][:3,3]-CS['upperarm_r'][:3,3]; u[2]=0; return u/np.linalg.norm(u)
def prof(CS,V=None):
    V=allv(CS) if V is None else V
    u=lat_u(CS); up=np.array([0,0,1.]); fw=np.cross(u,up); fw/=np.linalg.norm(fw)
    # make fw point to the face (+): head is in front of neck back
    if (CS['head'][:3,3]-V[CUR].mean(0))@fw<0: fw=-fw
    P=V[CUR]; return np.c_[P@fw,P@up]   # (forward, up)
PK=prof(CSK)
# lip = sharpest convex point on K curve in z window around nape (rel neck_01 -8..+8)
def bump(P,i0,i1):
    A=P[i0];B=P[i1];d=(B-A)/np.linalg.norm(B-A); n=np.array([d[1],-d[0]])   # normal
    if n[0]>0: n=-n          # point backward (forward coord negative)
    Q=P[i0:i1+1]; dist=(Q-A)@n
    # curvature radius via 3-point circle on 1 cm spacing
    r=[]
    for i in range(2,len(Q)-2):
        a,b,c=Q[i-2],Q[i],Q[i+2]
        ab=np.linalg.norm(a-b);bc=np.linalg.norm(b-c);ca=np.linalg.norm(c-a)
        cr=(b-a)[0]*(c-a)[1]-(b-a)[1]*(c-a)[0]
        r.append(ab*bc*ca/(2*abs(cr)) if abs(cr)>1e-9 else 1e9)
    return dist.max(),dist.argmax()+i0,min(r)
if __name__=='__main__':
    print('PP-driven bones (K editor local != key local):',len(DRV),DRV)
    print('groups sizes a%d b%d d%d e%d f%d g%d'%(len(GA),len(GB),len(GD),len(GE),len(GF),len(GG)), 'g=',GG[:20])
    # check build(all K) == CSK
    CA=build(set('abcdefg')); print('rebuild err',max(np.abs(CA[b][:3,3]-CSK[b][:3,3]).max() for b in BODY))
    # lip: most backward bump point of K in window rel neck_01: find convex corner
    zK=PK[:,1]-CSK['neck_01'][2,3]
    np.save(K_+'n1_PK.npy',PK)
    for i in range(len(CUR)): print('%2d z %6.2f fw %7.2f'%(i,zK[i],PK[i,0]))
