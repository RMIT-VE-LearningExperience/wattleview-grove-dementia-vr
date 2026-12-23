"""nk.py WHO : numbers of the neck opening in the arms-down pose (cm): neck edge of the front and back, skin of the neck by height"""
import sys; sys.argv=[sys.argv[0],sys.argv[1]]+sys.argv[2:]
src=open('shirt.py').read().split("exec(open(HERE")[0]; exec(src)
X=C.X; V1=b.posed(1.); np.set_printoptions(precision=1,suppress=True,linewidth=200)
for n in('FL','FR'): ids=C.g[C.bd[n,'neck']]; print(n,'neck cm (x y z)'); print((X[ids][::4]*100))
print('nx',X[C.ids('FL','nx')]*100, X[C.ids('FR','nx')]*100); print('slit',X[C.ids('FL','slit')][::3]*100,X[C.ids('FR','slit')][::3]*100); print('BK'); print(X[C.ids('BK','neck')][::6]*100)
NK=(b.W[:,b.group(('arm','hand'))].sum(1)<.3)
import math
for z in(1.46,1.48,1.50,1.52,1.54,1.56,1.58,1.60,1.62):
    z=z*k; s=V1[(abs(V1[:,2]-z)<.006)&NK&(np.hypot(V1[:,0],V1[:,1]-.02)<.14)]; c=np.array([0,.02]); a=np.arctan2(s[:,0]-c[0],-(s[:,1]-c[1])); r=np.hypot(s[:,0]-c[0],s[:,1]-c[1]); print('skin z %.3f'%z,'radius cm from (0,2) at angle 0(front)..180:',[(q,round(float(np.median(r[abs(a-math.radians(q))<.12])*100),1) if (abs(a-math.radians(q))<.12).any() else None) for q in(0,20,40,60,90,120,150,180)])
np.savez('/tmp/star3/col/%s_dbg.npz'%who,X=X,V=V1,F=b.F)
