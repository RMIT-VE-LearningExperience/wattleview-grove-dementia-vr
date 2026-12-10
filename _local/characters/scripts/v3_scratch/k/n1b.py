# N1 tables: lip bones + bump isolation. cwd = .../v3/j
exec(open('C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/n1.py').read().split(chr(10)+'if __name__')[0])
out=[]
def P_(s): print(s); out.append(s)
VK=allv(CSK); PK=prof(CSK,VK)
zK=PK[:,1]-CSK['neck_01'][2,3]
# lip = sharpest corner on K curve between z 0..8 (largest turn angle)
def turn(P,i):
    a=P[i]-P[i-2]; b=P[i+2]-P[i]; return np.degrees(np.arctan2(a[0]*b[1]-a[1]*b[0],a@b))
cand=[i for i in range(2,len(PK)-2) if 0<zK[i]<8]
iL=max(cand,key=lambda i:abs(turn(PK,i)))
i0=int(np.argmin(np.abs(zK-(zK[iL]-6)))); i1=int(np.argmin(np.abs(zK-(zK[iL]+6))))
P_('lip curve index %d z rel neck_01 %.2f turn %.1f deg ; window idx %d..%d (z %.2f..%.2f)'%(iL,zK[iL],turn(PK,iL),i0,i1,zK[i0],zK[i1]))
# ---- lip verts (Face) in K
VF=VK[:nF]
d=np.min(np.linalg.norm(VF[:,None,:]-VK[CUR[max(iL-3,0):iL+4]][None],axis=2),axis=1)
# widen laterally: verts near the lip band within 3 cm of midline
u=lat_u(CSK); lat=np.abs((VF-VK[CUR[iL]])@u)
fw=np.cross(u,[0,0,1.]); fw/=np.linalg.norm(fw)
if (CSK['head'][:3,3]-VK[CUR].mean(0))@fw<0: fw=-fw
zz=VF[:,2]-VK[CUR[iL],2]; back=(VF@fw)-(VK[CUR[iL]]@fw)
sel=np.where((lat<2.5)&(np.abs(zz)<2.0)&(back<0.6)&(back>-1.5))[0]
# keep only outer surface: per vert, must be within 0.8 of the back silhouette at its z and lateral
sel=sel[np.argsort(np.abs(zz[sel])+lat[sel]*0.3)][:40]
P_('lip Face verts: %d (lat<2.5, |dz|<2 around lip, outer skin)'%len(sel))
W=MS['Face']['W'][sel]; bl=MS['Face']['bl']
ws=W.sum(0)/len(sel)
DKf=DK['Face_pose']; CwF=np.linalg.inv(mat(DK['Face_comp']))
def rot_deg(M): R,_=split_scale(M); return np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)))
P_('%-28s %6s  %-10s %-30s %-30s %s'%('bone','meanW','follows','Body comp local vs ref (cm,deg,scale)','Face comp local vs ref','note'))
rows=[]
for j in np.argsort(-ws):
    if ws[j]<=0.02: break
    b=bl[j]
    fb=b
    while fb not in CSK: fb=FOLLOW[fb] if fb in FOLLOW else PAR[fb]
    # face comp: bone in its parent-equivalent frame
    Fb=CwF@mat(DKf[b]); Fr=mat(D['Face_ref'][b])
    if b in CSK:
        p=par(b); Lb=LK[b]; Lr=LR[b]
        bt='dT %.2f dR %.2f s %.3f'%(np.linalg.norm(Lb[:3,3]-Lr[:3,3]),rot_deg(Lb@np.linalg.inv(Lr)),np.linalg.norm(Lb[:3,:3],axis=0).mean())
        Fp=CwF@mat(DKf[p]) if p in DKf else np.eye(4); Frp=mat(D['Face_ref'][p]) if p in D['Face_ref'] else np.eye(4)
        Lf=np.linalg.inv(Fp)@Fb; Lfr=np.linalg.inv(Frp)@Fr
        ft='dT %.2f dR %.2f'%(np.linalg.norm(Lf[:3,3]-Lfr[:3,3]),rot_deg(Lf@np.linalg.inv(Lfr)))
        diff=np.abs(Fb-CSK[b]).max()
        note=('PP-driven' if b in DRV else 'keyed')+(' BODY!=FACE %.3f'%diff if diff>0.01 else ' body=face')
        par_moves=rot_deg(LK[p]@np.linalg.inv(LR[p])) if p else 0
    else:
        bt='(not in Body)'
        # local in the frame of the bone it follows (rigid carrier)
        Fp=CwF@mat(DKf[fb]); Frp=mat(D['Face_ref'][fb])
        Lf=np.linalg.inv(Fp)@Fb; Lfr=np.linalg.inv(Frp)@Fr
        ft='dT %.3f dR %.3f in %s frame'%(np.linalg.norm(Lf[:3,3]-Lfr[:3,3]),rot_deg(Lf@np.linalg.inv(Lfr)),fb)
        note='FROZEN at ref (rigid with %s; no face PP ABP)'%fb if np.linalg.norm(Lf[:3,3]-Lfr[:3,3])<0.01 else 'moves'
    P_('%-28s %6.3f  %-10s %-30s %-30s %s'%(b,ws[j],fb,bt,ft,note))
# ---- bump isolation
def B(CS):
    P=prof(CS); m,i,r=bump(P,i0,i1); return m,r,P
cases=[('R ref',set(),'R'),('K full',set('abcdefg'),'R')]
names={'a':'spine_01-05','b':'neck_01/02+head rot','c':'head scale','d':'clavicle_l/r','e':'upperarm and below','f':'PP-driven helpers','g':'root/pelvis/legs'}
for g in 'abcdefg': cases.append(('R + %s (%s)'%(g,names[g]),{g},'R'))
for g in 'abcdefg': cases.append(('K - %s (%s)'%(g,names[g]),{g},'K'))
P_('\nBUMP = max distance (cm) of the mid-sagittal back profile behind the chord, lip +-6 cm; rmin = smallest radius (cm, 2 cm 3-point)')
PR={}
for nm_,gs,base in cases:
    CS=build(gs,base=base); m,r,P=B(CS); PR[nm_]=P
    P_('%-36s bump %5.2f  rmin %6.2f'%(nm_,m,r))
np.save(K_+'n1_profiles.npy',{k:v for k,v in PR.items()},allow_pickle=True)
open(K_+'n1b_out.txt','w').write('\n'.join(out))
