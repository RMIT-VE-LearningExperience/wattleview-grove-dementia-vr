# P16 v3n keys = keys_v3k + sway-back kyphotic posture (from P15 gen_m.py) (world-axis edits per key, hierarchy order), feet locked.
# Run: python gen_m.py  (cwd = this folder). Writes data/p16/keys_v3n.npy + .json and prints bone measures.
import json, sys, numpy as np
exec(open('fk.py').read())
OUT = D + 'data/p16/'
import os; os.makedirs(OUT, exist_ok=True)
P = dict(  # degrees; flexion + = top forward about her right axis R. Start = P15 run4 (v3m) arms/hands/life.
    pelvis=-9.0, spine_01=-5.0, spine_02=-5.0, spine_03=8.0, spine_04=12.0, spine_05=12.0, neck_01=0.0, neck_02_share=0.8,
    leg_lean=2.0, clav_prot=6.5, clav_prot_r=10.0, clav_drop=3.0,
    add_l=3.5, add_r=2.5, ext_l=6.0, ext_r=7.0, elbow_l=0.0, elbow_r=0.0,
    breath=0.5, breath_n=4, wrist_amp=1.5, finger_amp=2.0)
if len(sys.argv) > 1: P.update(json.loads(sys.argv[1]))
FT = dict(index=(30, 35, 17), middle=(35, 40, 17), ring=(40, 45, 18), pinky=(45, 50, 18))
K0 = np.load(D + 'data/k/keys_v3k.npy'); N = len(K0); L = N - 1
def unit(v): return v / np.linalg.norm(v)
def ang(a, b): return np.degrees(np.arccos(np.clip(np.dot(unit(a), unit(b)), -1, 1)))
def rot_world(K, R, b, M):
    """make world rot of bone b = M @ W (children follow): local = Wp^T M Wp local"""
    i = IX[b]; p = PAR[i]; Wp = R[p]
    K[i, 3:7] = mq(Wp.T @ M @ Wp @ qm(K[i, 3:7]))
def set_world(K, R, b, W):
    i = IX[b]; K[i, 3:7] = mq(R[PAR[i]].T @ W)
def upd(K, R, Pp, bones):
    for b in bones:
        i = IX[b]; p = PAR[i]
        R[i] = R[p] @ qm(K[i, 3:7]); Pp[i] = Pp[p] + R[p] @ K[i, :3]
def frame(k):
    Kk = K0[k].copy(); R0, P0 = fk(Kk)
    Rt = P0[IX['upperarm_r']] - P0[IX['upperarm_l']]; Rt[2] = 0; Rt = unit(Rt)   # her right
    up = np.array([0, 0, 1.0]); F = np.cross(Rt, up)                              # her forward
    ph = 2 * np.pi * k / L
    br = P['breath'] * 0.5 * (1 - np.cos(P['breath_n'] * ph))                     # 0..breath, inhale = chest up/back
    # 1 pelvis tilt, thighs keep world
    R, _ = fk(Kk); rot_world(Kk, R, 'pelvis', rv(Rt, P['pelvis']))
    R, _ = fk(Kk)
    for s in 'lr': set_world(Kk, R, 'thigh_' + s, rv(Rt, P['leg_lean']) @ R0[IX['thigh_' + s]])
    R, _ = fk(Kk)
    for s in 'lr': set_world(Kk, R, 'foot_' + s, R0[IX['foot_' + s]])   # feet stay flat
    # 2 spine
    for b in ('spine_01', 'spine_02', 'spine_03', 'spine_04', 'spine_05', 'neck_01'):
        a = P[b] - (br if b in ('spine_04', 'spine_05') else 0) + (2 * br if b == 'neck_01' else 0)
        R, _ = fk(Kk); rot_world(Kk, R, b, rv(Rt, a))
    # 3 head level: total pitch change about Rt so far -> cancel on neck_02 / head
    R, _ = fk(Kk)
    E = R[IX['neck_01']] @ R0[IX['neck_01']].T
    tot = np.degrees(np.arccos(np.clip((np.trace(E) - 1) / 2, -1, 1))) * np.sign(np.dot([E[2, 1] - E[1, 2], E[0, 2] - E[2, 0], E[1, 0] - E[0, 1]], Rt))
    rot_world(Kk, R, 'neck_02', rv(Rt, -tot * P['neck_02_share']))
    R, _ = fk(Kk); set_world(Kk, R, 'head', R0[IX['head']])
    # 4 clavicles
    R, _ = fk(Kk)
    rot_world(Kk, R, 'clavicle_l', rv(up, P['clav_prot']) @ rv(F, P['clav_drop']))
    rot_world(Kk, R, 'clavicle_r', rv(up, -P.get('clav_prot_r', P['clav_prot'])) @ rv(F, -P['clav_drop']))
    # 5 upper arms: original world rot, then adduct (about F) + extend (about Rt, + = hand back)
    R, _ = fk(Kk)
    set_world(Kk, R, 'upperarm_l', rv(F, P['add_l']) @ rv(Rt, P['ext_l']) @ R0[IX['upperarm_l']])
    set_world(Kk, R, 'upperarm_r', rv(F, -P['add_r']) @ rv(Rt, P['ext_r']) @ R0[IX['upperarm_r']])
    R, _ = fk(Kk)
    for s in 'lr':
        if P['elbow_' + s]: rot_world(Kk, R, 'lowerarm_' + s, rv(Rt, -P['elbow_' + s]))
    # 6 wrist life (about Rt), different phase per hand
    R, _ = fk(Kk)
    for s, phs in (('l', 0.0), ('r', 2.1)):
        rot_world(Kk, R, 'hand_' + s, rv(Rt, P['wrist_amp'] * np.sin(ph + phs)))
    # 7 fingers: absolute curl targets (A15 position method for MCP/PIP, axis method for DIP) + life
    R, Pp = fk(Kk)
    for s, phs in (('l', 0.0), ('r', 1.7)):
        for fi, (fg, tg) in enumerate(FT.items()):
            life = P['finger_amp'] * np.sin(2 * ph + phs + 0.35 * fi)
            for j, (b, tgt) in enumerate(zip(('%s_01_%s', '%s_02_%s', '%s_03_%s'), tg)):
                b = b % (fg, s); pb = PAR[IX[b]]
                for it in range(3):
                    upd(Kk, R, Pp, ['%s_01_%s' % (fg, s), '%s_02_%s' % (fg, s), '%s_03_%s' % (fg, s)])
                    a_par = Pp[IX[b]] - Pp[pb]
                    if j < 2:
                        c = IX[('%s_02_%s' if j == 0 else '%s_03_%s') % (fg, s)]; d = Pp[c] - Pp[IX[b]]
                    else:
                        t3 = Kk[IX[b], :3]; d = R[IX[b]] @ (t3 / np.linalg.norm(t3)); a_par = R[pb] @ (t3 / np.linalg.norm(t3))
                    cur = ang(a_par, d)
                    ax = np.cross(a_par, d)
                    if np.linalg.norm(ax) < 1e-4 * np.linalg.norm(a_par) * np.linalg.norm(d):
                        ax = R[IX['hand_' + s]] @ np.array([0, 0, 1.0])
                    rot_world(Kk, R, b, rv(unit(ax), tgt + life * (1.0 if j < 2 else 0.5) - cur))
        # thumb: small life only
        R, _ = fk(Kk); rot_world(Kk, R, 'thumb_02_' + s, rv(R[IX['hand_' + s]] @ np.array([0, 0, 1.0]), 0.5 * P['finger_amp'] * np.sin(2 * ph + phs + 1.0)))
    # 8 feet lock: move pelvis so the mean foot position matches v3k
    R, Pn = fk(Kk)
    dlt = 0.5 * ((Pn[IX['foot_l']] - P0[IX['foot_l']]) + (Pn[IX['foot_r']] - P0[IX['foot_r']]))
    Kk[IX['pelvis'], :3] -= ACT_R.T @ dlt
    return Kk
def meas(Kk):
    R, B = fk(Kk); b = {n: B[IX[n]] for n in NAMES}; o = {}
    t = b['neck_01'] - b['pelvis']; o['lean'] = np.degrees(np.arctan2(t[0], t[2]))
    for s in 'lr':
        o['knee_' + s] = ang(b['calf_' + s] - b['thigh_' + s], b['foot_' + s] - b['calf_' + s])
        o['elbow_' + s] = ang(b['lowerarm_' + s] - b['upperarm_' + s], b['hand_' + s] - b['lowerarm_' + s])
        ua = b['lowerarm_' + s] - b['upperarm_' + s]; tr = b['pelvis'] - b['neck_01']; o['abd_' + s] = ang(ua[1:], tr[1:])
        o['wrist_' + s] = b['hand_' + s][0] - b['thigh_' + s][0]
        o['prot_' + s] = b['upperarm_' + s][0] - b['thigh_' + s][0]
        for fg in ('index', 'middle', 'ring', 'pinky'):
            m0, p1, p2, p3 = (b['%s_%s_%s' % (fg, k, s)] for k in ('metacarpal', '01', '02', '03'))
            o['%s_%s' % (fg, s)] = (round(ang(p1 - m0, p2 - p1), 1), round(ang(p2 - p1, p3 - p2), 1))
    o['foot_l_z'] = b['foot_l'][2]; o['ball_l_z'] = b['ball_l'][2]; o['head_z'] = b['head'][2]
    o['headfwd_vs_c7'] = b['head'][0] - b['neck_01'][0]
    o['pelv_fwd_ankle'] = b['pelvis'][0] - 0.5 * (b['foot_l'][0] + b['foot_r'][0])
    o['t8_back_vs_pelvis'] = b['spine_03'][0] - b['pelvis'][0]
    o['ball_r_z'] = b['ball_r'][2]
    return o
if __name__ == '__main__':
    K = np.array([frame(k) for k in range(N)])
    np.save(OUT + 'keys_v3n.npy', K)
    json.dump({'names': NAMES, 'k': np.round(K, 6).tolist(), 'params': P}, open(OUT + 'keys_v3n.json', 'w'))
    def mf(KK, f):  # clip frame f (24 fps) -> keys (30 fps), mean of the two neighbours
        x = f * 30 / 24.0; a = int(np.floor(x)); w = x - a
        ka = KK[a] if w == 0 else KK[a] * (1 - w) + KK[min(a + 1, L)] * w
        ka = ka.copy()
        for i in range(len(ka)): ka[i, 3:7] /= np.linalg.norm(ka[i, 3:7])
        return ka
    K1 = np.load(D + 'data/p15/keys_v3m.npy')
    for f in (0, 150, 240):
        o0 = meas(mf(K0, f)); o1 = meas(mf(K, f))
        om = meas(mf(K1, f)); print('f%d' % f, {k: tuple(np.round(x[k], 1) for x in (o0, om, o1)) for k in o0 if not isinstance(o0[k], tuple)})
    print('params', P)
