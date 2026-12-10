import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import v8common as C, v8shape as S, v8garm as G
arm, body = C.load_body(C.DEFAULT_BODY)
F = S.make_fit(body, arm); L = S.measure(F, arm); D = G.design(F, L)
P, lab = F.P, F.lab
for k in ("crotch_z","hip_z","waist_z","bust_z","armpit_z","floor"):
    print(k, round(L[k]*100,1))
for k in ("sh_l","el_l","wr_l","acro_l","kn_l","an_l","bust"):
    print(k, [round(c*100,1) for c in L[k]])
print("neck", F.neck)
# inner thigh gap
for z in np.arange(L["crotch_z"]-0.02, 0.2, -0.04):
    m = (lab==S.LEG)&(abs(P[:,2]-z)<0.005)
    l = P[m&(P[:,0]>0)]; r = P[m&(P[:,0]<0)]
    print("z %.1f  inner L %.2f R %.2f" % (z*100, l[:,0].min()*100 if len(l) else -1, r[:,0].max()*100 if len(r) else -1))
for nm,z in (("bust",L["bust_z"]),("waist",L["waist_z"]),("hip",L["hip_z"])):
    m=(lab!=S.ARM)&(abs(P[:,2]-z)<0.005); print(nm,"hull girth", round(S.perimeter(S.hull2d(P[m][:,:2]))*100,1))
print("fam counts", np.bincount(lab))
import time; t=time.time()
