# v3k keys: keys_v3i + per-frame world-lateral pitch on spine_03..head (constant spread, scaled neck idle if a step > STEPMAX)
# then upper arms keep their v3i world rotation. Run with cwd = .../v3/j (needs b2.py, meas.py, nm.py, sil.py there).
import sys, json
exec(open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/k1.py").read().split("if __name__")[0])
OUT='C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
T150=np.array([-3.0,-2.0,3.6,3.2,3.2]); S3=-4.0; STEPMAX=5.0
CHB=['spine_04','spine_05','neck_01','neck_02','head']
def q2m(q): return mat(np.r_[0,0,0,q,1,1,1])[:3,:3]
def m2q(R):
    w=np.sqrt(max(0,1+R[0,0]+R[1,1]+R[2,2]))/2
    x=np.sqrt(max(0,1+R[0,0]-R[1,1]-R[2,2]))/2*np.sign(R[2,1]-R[1,2])
    y=np.sqrt(max(0,1-R[0,0]+R[1,1]-R[2,2]))/2*np.sign(R[0,2]-R[2,0])
    z=np.sqrt(max(0,1-R[0,0]-R[1,1]+R[2,2]))/2*np.sign(R[1,0]-R[0,1])
    q=np.array([x,y,z,w]); return q/np.linalg.norm(q)
NK=json.load(open(H+'keys_v3i.json'))['names']; J_={n:i for i,n in enumerate(KN)}
def frame_u(CS):
    uu=CS['upperarm_l'][:3,3]-CS['upperarm_r'][:3,3]; uu[2]=0; return uu/np.linalg.norm(uu)
def stepsu(CS,uu): return np.array([relp(CS,a,b,uu) for a,b in PAIRS])
def apply(K2,k,CSo,d,uu):
    # d: pitch deg for [spine_03]+CHB about world uu at each bone pivot, using the ORIGINAL world rotations (additive about one axis)
    for b,a in zip(['spine_03']+CHB,d):
        if a==0: continue
        Rb=R3(CSo[b]); E=Rb.T@rv2m(np.radians(a)*uu)@Rb
        j=J_[b]; K2[k,j,3:7]=m2q(q2m(KEYS[k,j,3:7])@E)
def gen(scale):
    K2=KEYS.copy(); ST=[]; FP=[]
    CS150=csmats(loc_of(150)); s150=stepsu(CS150,frame_u(CS150))
    for k in range(len(KEYS)):
        CSo=csmats(loc_of(k)); uu=frame_u(CSo); sk=stepsu(CSo,uu)
        tgt=T150+scale*(sk-s150)
        d=[S3]+list(tgt-sk)
        apply(K2,k,CSo,d,uu)
        # arms: keep v3i world rotation of upperarm
        lo={n:K2[k,j].copy() for j,n in enumerate(KN)}; CSn=csmats(lo)
        for s in 'lr':
            b='upperarm_'+s; p=PAR[b]
            Rl=R3(CSn[p]).T@R3(CSo[b]); K2[k,J_[b],3:7]=m2q(Rl)
        lo={n:K2[k,j].copy() for j,n in enumerate(KN)}; CSn=csmats(lo)
        ST.append(stepsu(CSn,uu))
        FP.append(-np.degrees(m2rv(R3(CSn['head'])@R3(CSo['head']).T)@uu))
    return K2,np.array(ST),np.array(FP)
if __name__=='__main__':
    sc=1.0
    while True:
        K2,ST,FP=gen(sc)
        mx=np.abs(ST).max()
        print('scale %.2f max|step| %.2f per joint max %s min %s'%(sc,mx,np.abs(ST).max(0).round(2),ST.min(0).round(2)))
        if mx<=STEPMAX or sc<=0.05: break
        sc-=0.1
    print('f150 steps',ST[150].round(2),'face pitch change vs v3i f150 %.2f'%FP[150],'min/max face pitch change %.2f %.2f'%(FP.min(),FP.max()))
    np.save(OUT+'keys_v3k.npy',K2); np.save(OUT+'steps_v3k.npy',ST)
    json.dump({'names':NK,'k':np.round(K2,6).tolist(),'scale':sc,'T150':T150.tolist(),'S3':S3},open(OUT+'keys_v3k.json','w'))
    # sanity: f150 keys vs pose_edit model
    lo={n:K2[150,j].copy() for j,n in enumerate(KN)}; CSk=csmats(lo)
    CSp=pose_edit(pitch_edit([S3]+list(T150-S0)))
    print('f150 head pos keys vs model diff',np.abs(CSk['head'][:3,3]-csmats(loc_of(150))['head'][:3,3]-(CSp['head'][:3,3]-CS0['head'][:3,3])).max().round(3))
    print('written')
