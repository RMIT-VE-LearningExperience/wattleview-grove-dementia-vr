exec(open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/k1.py").read().split("if __name__")[0])
# children of the chain: local deviation from ref local
CHN={'spine_03','spine_04','spine_05','neck_01','neck_02','head'}
for b in sorted(LOC0):
    p=PAR.get(b)
    if p in CHN and b in D['Body_ref']:
        Lr=Lref(b); L=LOC0[b]
        ang=np.degrees(np.linalg.norm(m2rv(R3(L)@R3(Lr).T))); dt=np.linalg.norm(L[:3,3]-Lr[:3,3])
        sc=np.linalg.norm(L[:3,:3],axis=0)
        print('%-28s parent %-9s rotdev %6.2f deg  tdev %5.2f cm  scale %s %s'%(b,p,ang,dt,sc.round(3),'HELPER' if b in HELPERS else ''))
# ref-pose measures
CSr={b:mat(D['Body_ref'][b]) for b in D['Body_ref']}
R,_=measure(CSr)
print('REF CVA %.1f tragfwd %.2f C7dev %.2f C7z %.2f shdz %.2f seam %.3f'%(R['CVA'],R['tragus_fwd_acr'],R['C7_dev'],R['C7_z'],R['shoulder_dz'],R['seam_max']))
print('REF steps',steps(CSr).round(2))
