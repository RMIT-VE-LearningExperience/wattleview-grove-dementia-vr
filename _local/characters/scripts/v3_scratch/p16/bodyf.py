import json, sys, numpy as np
exec(open('fk.py').read())
def unit(v): return v/np.linalg.norm(v)
def bm(K):
    R, B = fk(K); b = lambda n: B[IX[n]]
    Rt = b('thigh_r') - b('thigh_l'); Rt[2] = 0; Rt = unit(Rt); F = np.cross(Rt, [0, 0, 1.0])
    o = {}
    for s, sg in (('l', -1), ('r', 1)):
        d = b('hand_' + s) - b('thigh_' + s); o['wf_' + s] = round(float(d @ F), 1); o['wlat_' + s] = round(float(sg * (d @ Rt)), 1)
        e = b('upperarm_' + s) - b('thigh_' + s); o['prot_' + s] = round(float(e @ F), 1)
        ua = b('lowerarm_' + s) - b('upperarm_' + s); v = np.array([ua @ Rt, ua[2]])
        o['abd_' + s] = round(float(np.degrees(np.arctan2(abs(v[0]), -v[1]))), 1)
    return o
def mf(KK, f):
    x = f*30/24.0; a = int(np.floor(x)); w = x-a; k = KK[a]*(1-w)+KK[min(a+1, len(KK)-1)]*w
    for i in range(len(k)): k[i, 3:7] /= np.linalg.norm(k[i, 3:7])
    return k
if __name__ == '__main__':
    K0 = np.load(D+'data/k/keys_v3k.npy'); K1 = np.load(D+'data/p15/keys_v3m.npy'); K2 = np.load(D+'data/p16/keys_v3n.npy')
    for f in (0, 150, 240):
        for n, KK in (('v3k', K0), ('v3m', K1), ('v3n', K2)): print(f, n, bm(mf(KK, f)))
