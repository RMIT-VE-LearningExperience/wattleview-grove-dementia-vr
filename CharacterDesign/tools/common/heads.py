import json,sys,numpy as np
np.seterr(all='ignore')
for t in sys.argv[1:]:
    j=json.load(open(f'/tmp/star3/{t}.json')); F=np.array(j['Face']); B=np.array(j['Body']); b=j['bones']; z0=B[:,2].min(); H=F[:,2].max()-z0; hb=np.array(b['head'][:3])
    M=F[abs(F[:,0])<1]; top=F[:,2].max(); fr=M[M[:,1]>hb[1]+7]; chin=fr[:,2].min(); 
    # menton: lowest point of forward part of midline within head zone
    up=F[F[:,2]>hb[2]]; print(f"{t:10} H {H:.1f} chin-top {top-chin:.1f} ({(top-chin)/H:.3f}) headlen {np.ptp(M[M[:,2]>hb[2]+5][:,1]):.1f} width {np.ptp(F[(F[:,2]>top-9)][:,0]):.1f}")
