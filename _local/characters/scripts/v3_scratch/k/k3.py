exec(open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/k1.py").read().split("if __name__")[0])
CSr={b:mat(D['Body_ref'][b]) for b in D['Body_ref']}
nzr=D['Body_ref']['neck_01'][2]
def wp(CS,b):  # world pitch vs ref about u (+ = extension/back)
    return np.degrees(m2rv(R3(CS[b])@R3(CSr[b]).T)@u)
# back midline verts in ref, z -6..+10 rel neck_01; dominant bones
for k in ('Face','Body'):
    m=MS[k]; X=m['X']; W=m['W']
    sel=np.where((np.abs(X[:,0])<0.8)&(X[:,2]>nzr-6)&(X[:,2]<nzr+10))[0]
    # back-most per 1cm z
    for z in np.arange(-6,10,1.0):
        s=sel[(X[sel,2]-nzr>=z)&(X[sel,2]-nzr<z+1)]
        if not len(s): continue
        i=s[X[s,1].argmin()]
        top=np.argsort(-W[i])[:3]
        print(k,'z %5.1f y %6.2f'%(X[i,2]-nzr,X[i,1]),' '.join('%s:%.2f'%(m['bl'][t],W[i,t]) for t in top if W[i,t]>0.03))
CA=pose_edit(pitch_edit(cand([-2.5,-2.5,2,2,2])))
for b in ('pelvis','spine_01','spine_02','spine_03','spine_04','spine_05','neck_01','neck_02','head','clavicle_l','clavicle_r'):
    print('%-11s world pitch vs ref: v3i %6.1f  A %6.1f'%(b,wp(CS0,b),wp(CA,b)))
for b in sorted(FOLLOW):
    if 'Neck' in b or 'neck' in b: print('FOLLOW',b,'->',FOLLOW[b], 'parent', PAR.get(b))
