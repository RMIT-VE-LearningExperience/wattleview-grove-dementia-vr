# P15 offline FK for keys (391 x 342 x [t3,q4(xyzw),s3]); world = actor(0,0,6, yaw -90) * component space.
import json, numpy as np
D = 'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/'
H = json.load(open(D + 'p16/hier.json'))
NAMES = H['names']; IX = {n: i for i, n in enumerate(NAMES)}
PAR = [IX.get(p, -1) for p in H['parent']]
def qm(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def mq(R):
    t = np.trace(R)
    if t > 0:
        s = np.sqrt(t+1)*2; w = s/4; x = (R[2,1]-R[1,2])/s; y = (R[0,2]-R[2,0])/s; z = (R[1,0]-R[0,1])/s
    else:
        i = np.argmax(np.diag(R))
        if i == 0:
            s = np.sqrt(1+R[0,0]-R[1,1]-R[2,2])*2; w = (R[2,1]-R[1,2])/s; x = s/4; y = (R[0,1]+R[1,0])/s; z = (R[0,2]+R[2,0])/s
        elif i == 1:
            s = np.sqrt(1+R[1,1]-R[0,0]-R[2,2])*2; w = (R[0,2]-R[2,0])/s; x = (R[0,1]+R[1,0])/s; y = s/4; z = (R[1,2]+R[2,1])/s
        else:
            s = np.sqrt(1+R[2,2]-R[0,0]-R[1,1])*2; w = (R[1,0]-R[0,1])/s; x = (R[0,2]+R[2,0])/s; y = (R[1,2]+R[2,1])/s; z = s/4
    q = np.array([x, y, z, w]); return q/np.linalg.norm(q)
def rv(axis, deg):
    a = np.asarray(axis, float); a = a/np.linalg.norm(a); t = np.radians(deg)
    K = np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
ACT_R = qm(H['actor'][3:7]); ACT_T = np.array(H['actor'][:3])
def fk(K):
    """K: 342x10 local keys -> world rot (342x3x3, no scale) and pos (342x3); scale applied to child offsets (UE: parent scale scales child translation)."""
    n = len(NAMES); R = np.zeros((n,3,3)); P = np.zeros((n,3)); S = np.zeros((n,3))
    for i in range(n):
        t = K[i,:3]; r = qm(K[i,3:7]); s = K[i,7:10]; p = PAR[i]
        if p < 0:
            R[i] = ACT_R@r; P[i] = ACT_R@t + ACT_T; S[i] = s
        else:
            R[i] = R[p]@r; P[i] = P[p] + R[p]@(S[p]*t); S[i] = S[p]*s
    return R, P
def load_keys(path=D + 'data/k/keys_v3k.npy'):
    K = np.load(path)
    names = json.load(open(D + 'data/k/keys_v3k.json'))['names'] if False else None
    return K
