"""truth.py : reads the shapes of dumpskin.py. T(dir,name,frame) -> (points in m, floor at 0 as in the offline scene), triangles."""
import numpy as np,os
SOLE=float(os.environ.get("SOLE",.01))
def T(d,n,f): V=np.fromfile(f'{d}/{n}_{f:03d}.f32','f4').reshape(-1,3).astype(float)/100; V[:,2]-=SOLE; return V,np.fromfile(f'{d}/{n}.i32','i4').reshape(-1,3)
