p='motion/retarget.py'; s=open(p).read(); a="sc=lambda q,k: q if k==1 else slerp(np.broadcast_to(I,q.shape),q,np.full(len(q),k));"; assert a in s
open(p,'w').write(s.replace(a,"sc=lambda q,k: q if np.isscalar(k) and k==1 else slerp(np.broadcast_to(I,q.shape),q,np.broadcast_to(np.asarray(k(r.t) if callable(k) else k,float),(len(q),)));",1))
p='motion/perf.py'; s=open(p).read()
def R(a,b):
    global s; assert a in s,a; s=s.replace(a,b,1)
R("home=4.4,arm=.8,spine=.8,footz=.7)","home=4.4,arm=.8,spine=.8,footz=.8,neck=lambda t:1-.5*bump(t,5.2,6.2,7.6,8.4))")
R("a=(24,14),d=(560,500),z=(82,84),up=(14,10),fov=34.5","a=(24,14),d=(500,450),z=(82,85),up=(14,10),fov=34.5")
R("d=(250,228),z=(114,119),up=(8,4),fov=33","d=(262,240),z=(119,122),up=(8,4),fov=35.5")
R("        w=.42*bump(t,6.9","        shut(f)\n        w=.42*bump(t,6.9")
R("lids=.10+.10*bump(t,4.2,5.2,6.6,7.0)","lids=.04+.12*bump(t,4.2,5.2,6.6,7.0)")
R("    def start(n,parts","    def shut(f):\n        \"\"\"closed lips: a quiet smile\"\"\"\n        for k in f:\n            g=0. if any(x in k for x in('jawopen','lowerlipdepress','lipspart')) else .25 if 'upperlipraise' in k else .5 if 'squintinner' in k else 1.\n            if g<1: f[k]=[v*g for v in f[k]]\n    def start(n,parts")
open(p,'w').write(s); print('EDITED')
