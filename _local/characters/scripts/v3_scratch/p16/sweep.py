# P16 quick sweep: gen_n frame(150) for param sets -> lean, prot/wrist body frame, head fwd, t8 back
import json, sys, numpy as np
sys.argv = ['x']; exec(open('gen_n.py').read().split("if __name__ == '__main__':")[0])
exec(open('bodyf.py').read().split("if __name__ == '__main__':")[0])
base = dict(P)
for js in sys.stdin.read().strip().split('\n'):
    P.clear(); P.update(base); P.update(json.loads(js))
    x = 150 * 30 / 24.0; k = int(x)
    Kk = frame(k); o = meas(Kk); b = bm(Kk)
    _, Bp = fk(Kk); hv = Bp[IX['head']] - Bp[IX['neck_01']]; o['cva_b'] = np.degrees(np.arctan2(hv[2], hv[0])); o['ub_x'] = Bp[IX['spine_04']][0]; o['nk_x'] = Bp[IX['neck_01']][0]; o['hd_x'] = Bp[IX['head']][0]
    print(js, {kk: round(float(o[kk]), 1) for kk in ('lean', 'headfwd_vs_c7', 'pelv_fwd_ankle', 't8_back_vs_pelvis', 'head_z', 'cva_b', 'ub_x', 'nk_x', 'hd_x')}, b)
