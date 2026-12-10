exec(open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/k3.py").read().split("# back midline")[0])
CA=pose_edit(pitch_edit(cand([-2.5,-2.5,2,2,2])))
for b in ('clavicle_scap_l','clavicle_scap_r','clavicle_l','clavicle_r'):
    if b in CS0: print('%-16s parent %s world pitch vs ref v3i %6.1f A %6.1f ; local rotdev v3i %.1f'%(b,PAR.get(b),wp(CS0,b),wp(CA,b),np.degrees(np.linalg.norm(m2rv(R3(LOC0[b])@R3(Lref(b)).T)))))
def midprof(CS,n1z,X=None):
    if X is None: X=np.vstack([skin('Face',CS),skin('Body',CS)])
    m=np.abs(X[:,0])<0.8
    out=[]
    for z in np.arange(-6,10.01,0.5):
        s=X[m&(np.abs(X[:,2]-n1z-z)<0.25)&(X[:,1]<0)]
        out.append(s[:,1].min() if len(s) else np.nan)
    return np.array(out)
Xr=np.vstack([MS['Face']['X'],MS['Body']['X']])
P={'ref':midprof(None,nzr,Xr),'v3i':midprof(CS0,CS0['neck_01'][2,3]),'A':midprof(CA,CA['neck_01'][2,3])}
zz=np.arange(-6,10.01,0.5)
print('z     '+' '.join('%6.1f'%z for z in zz[::2]))
for k,v in P.items(): print('%-5s '%k+' '.join('%6.2f'%x for x in v[::2]))
for k,v in P.items():
    sl=np.degrees(np.arctan2(np.diff(v),0.5)); print('%-5s slope '%k+' '.join('%4.0f'%x for x in sl[::2]))
