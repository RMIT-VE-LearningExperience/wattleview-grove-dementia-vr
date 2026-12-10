# A15 measures outside the editor: bones (f0/f150/f240 json) + silhouettes (base-colour masks, ortho 320 cm).
import json, math, os, sys
import numpy as np
from PIL import Image
D = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/a15_audit'
FLOOR = 4.907
S = 320.0 / 1920.0
R = {}


def V(a): return np.array(a, float)


def ang(a, b):
    a, b = V(a), V(b); c = a.dot(b) / np.linalg.norm(a) / np.linalg.norm(b)
    return math.degrees(math.acos(max(-1, min(1, c))))


def load(f):
    return json.load(open(os.path.join(D, 'f%d.json' % f)))


def meta(d, name):
    return [m for m in d['meta'] if m['name'] == name][0]


def mask(name):
    return np.asarray(Image.open(os.path.join(D, name + '.png')).convert('RGB')).max(2) >= 2


def zrow(m, z):  # world z -> row
    return int(round(540 - (z - m['cam'][2]) / S - 0.5))


def rowz(m, v): return m['cam'][2] + (540 - (v + 0.5)) * S


def colw(m, u, ax):  # column -> world coordinate on axis ax (0 x, 1 y)
    return m['cam'][ax] + m['right'][ax] * ((u + 0.5) - 960) * S


def wcol(m, w, ax):
    return int(round((w - m['cam'][ax]) / (m['right'][ax] * S) + 960 - 0.5))


def runs(row):
    r, on = [], None
    for i, x in enumerate(row):
        if x and on is None: on = i
        if not x and on is not None: r.append((on, i - 1)); on = None
    if on is not None: r.append((on, len(row) - 1))
    return r


def run_at(row, u):
    for a, b in runs(row):
        if a <= u <= b: return a, b
    return None


def bones(f):
    d = load(f)['bones']; b = {k: V(v) for k, v in d['body'].items()}; fc = {k: V(v) for k, v in d['face'].items()}
    o = {}
    up = V([0, 0, 1])
    o['shoulder_jc_breadth'] = np.linalg.norm(b['upperarm_l'] - b['upperarm_r'])
    t = b['neck_01'] - b['pelvis']; o['trunk_lean_fwd'] = math.degrees(math.atan2(t[0], t[2]))
    o['trunk_lean_side'] = math.degrees(math.atan2(t[1], t[2]))
    h = b['head'] - b['neck_01']; o['neck_head_pitch_fwd'] = math.degrees(math.atan2(h[0], h[2]))
    for s in 'lr':
        o['knee_flex_' + s] = ang(b['calf_' + s] - b['thigh_' + s], b['foot_' + s] - b['calf_' + s])
        o['elbow_flex_' + s] = ang(b['lowerarm_' + s] - b['upperarm_' + s], b['hand_' + s] - b['lowerarm_' + s])
        ua = b['lowerarm_' + s] - b['upperarm_' + s]; tr = b['pelvis'] - b['neck_01']
        o['abduct_front_' + s] = ang(ua[1:], tr[1:])
        o['upperarm_flex_side_' + s] = math.degrees(math.atan2(ua[0], -ua[2]))
        o['wrist_fwd_of_hip_' + s] = b['hand_' + s][0] - b['thigh_' + s][0]
        o['wrist_lat_of_hip_' + s] = abs(b['hand_' + s][1]) - abs(b['thigh_' + s][1])
        o['upperarm_len_' + s] = np.linalg.norm(ua)
        o['forearm_len_' + s] = np.linalg.norm(b['hand_' + s] - b['lowerarm_' + s])
        for fg in ('index', 'middle'):
            m0, p1, p2, p3 = (b['%s_%s_%s' % (fg, k, s)] for k in ('metacarpal', '01', '02', '03'))
            o['%s_MCP_%s' % (fg, s)] = ang(p1 - m0, p2 - p1)
            o['%s_PIP_%s' % (fg, s)] = ang(p2 - p1, p3 - p2)
        m1, m2, m3 = b['middle_01_' + s], b['middle_02_' + s], b['middle_03_' + s]
        dist = np.linalg.norm(m3 - m2) * 0.8 + 0.6  # distal phalanx + pad: ESTIMATE
        o['hand_len_est_' + s] = np.linalg.norm(m1 - b['hand_' + s]) + np.linalg.norm(m2 - m1) + np.linalg.norm(m3 - m2) + dist
        o['hand_breadth_mcp_' + s] = np.linalg.norm(b['index_01_' + s] - b['pinky_01_' + s]) if 'pinky_01_' + s in b else float('nan')
        fv = b['ball_' + s] - b['foot_' + s]; o['foot_yaw_' + s] = math.degrees(math.atan2(fv[1], fv[0]))
    o['stance_ankle'] = np.linalg.norm((b['foot_l'] - b['foot_r'])[:2])
    pv = b['thigh_r'] - b['thigh_l']; o['pelvis_yaw'] = math.degrees(math.atan2(-pv[0], pv[1]))
    sv = b['upperarm_r'] - b['upperarm_l']; o['shoulder_yaw'] = math.degrees(math.atan2(-sv[0], sv[1]))
    o['protraction_l'] = b['upperarm_l'][0] - b['thigh_l'][0]; o['protraction_r'] = b['upperarm_r'][0] - b['thigh_r'][0]
    o['head_axes'] = d['head_axes']
    return o, b, fc


def side(f, cfg='a'):
    """Left profile mask: stature, vertex, menton, head height, CVA, bust, abdomen, kyphosis, occiput-wall."""
    d = load(f); m = meta(d, 'm_%s_f%d_left' % (cfg, f)); M = mask(m['name'])
    o, b, fc = bones(f)
    rows = np.where(M.any(1))[0]; top = rows.min()
    o2 = {}
    o2['vertex_z'] = rowz(m, top); o2['stature'] = o2['vertex_z'] - FLOOR
    # front (max world x) and back (min world x) per row
    def fb(v):
        cols = np.where(M[v])[0]
        if len(cols) == 0: return None
        xs = [colw(m, c, 0) for c in (cols.min(), cols.max())]
        return max(xs), min(xs)
    prof = {}
    for v in range(top, zrow(m, FLOOR) + 1):
        r = fb(v)
        if r: prof[round(rowz(m, v), 3)] = r
    zs = sorted(prof)
    # head axis: choose head bone axis closest to world up in the XZ plane
    ax = max((V(a) for a in d['bones']['head_axes'].values()), key=lambda a: abs(a[2])); ax = ax * np.sign(ax[2])
    hz = b['head'][2]
    # menton: in head z-40..head z, front profile; chin = largest drop of front x going down
    cand = [z for z in zs if hz - 25 < z < hz - 3]
    fx = np.array([prof[z][0] for z in cand])
    dfx = np.diff(fx)  # z ascending: drop going down = positive diff going up
    k = int(np.argmax(dfx))
    o2['menton_z'] = cand[k + 1]; o2['menton_x'] = prof[cand[k + 1]][0]
    # vertex along head axis: projection of the top silhouette points
    pts = [(prof[z][0], z) for z in zs if z > hz] + [(prof[z][1], z) for z in zs if z > hz]
    a2 = np.array([ax[0], ax[2]]); a2 = a2 / np.linalg.norm(a2)
    pv = max(pts, key=lambda p: p[0] * a2[0] + p[1] * a2[1])
    o2['head_axis_tilt_fwd'] = math.degrees(math.atan2(a2[0], a2[1]))
    o2['head_height_axis'] = (pv[0] - o2['menton_x']) * a2[0] + (pv[1] - o2['menton_z']) * a2[1]
    o2['head_height_vert'] = o2['vertex_z'] - o2['menton_z']
    o2['heads_tall'] = o2['stature'] / o2['head_height_axis']
    # CVA: tragus ~ FACIAL_L_Ear socket; C7 ~ back skin at neck_01 z
    tr = fc.get('FACIAL_L_Ear'); zc7 = b['neck_01'][2]
    zc = min(zs, key=lambda z: abs(z - zc7)); c7 = (prof[zc][1], zc)
    o2['c7_back_x'] = c7[0]; o2['tragus'] = list(tr)
    o2['CVA'] = math.degrees(math.atan2(tr[2] - c7[1], tr[0] - c7[0]))
    # bust: most forward point z 100-135
    zb = [z for z in zs if 100 < z < 135]; bz = max(zb, key=lambda z: prof[z][0])
    o2['bust_z'] = bz - FLOOR; o2['bust_x'] = prof[bz][0]; o2['bust_ratio'] = o2['bust_z'] / o2['stature']
    ub = [z for z in zs if bz - 20 < z < bz - 3]; uz = min(ub, key=lambda z: prof[z][0])
    o2['underbust_x'] = prof[uz][0]; o2['underbust_z'] = uz - FLOOR
    o2['bust_proj_over_underbust'] = o2['bust_x'] - o2['underbust_x']
    ab = [z for z in zs if 80 < z < 105]; az_ = max(ab, key=lambda z: prof[z][0])
    o2['abdomen_front_x'] = prof[az_][0]; o2['abdomen_z'] = az_ - FLOOR
    o2['bust_proj_over_abdomen'] = o2['bust_x'] - o2['abdomen_front_x']
    o2['abdomen_depth_max'] = max(prof[z][0] - prof[z][1] for z in ab)
    o2['chest_depth_at_bust'] = prof[bz][0] - prof[bz][1]
    # kyphosis surface: tangents of back line at C7 (neck_01 z) and T12 (~spine_02 z = between spine_01 and spine_03)
    zt12 = (b['spine_01'][2] + b['spine_03'][2]) / 2.0
    def tang(z0):
        zz = [z for z in zs if abs(z - z0) <= 3.0]; xx = [prof[z][1] for z in zz]
        p = np.polyfit(zz, xx, 1); return math.degrees(math.atan(p[0]))  # dx/dz: + = back line leans forward going up
    tc7, tt12 = tang(zc7 - 2), tang(zt12)
    o2['back_tangent_c7'] = tc7; o2['back_tangent_t12'] = tt12; o2['kyphosis_surface'] = tc7 - tt12
    o2['t12_z'] = zt12
    # occiput-to-wall: plane at the rearmost of buttocks (z 70-95), upper back (z 105-135), heels (z<12)
    rear = min(prof[z][1] for z in zs if 70 < z < 95 or 105 < z < 135 or z < 12)
    occ = min(prof[z][1] for z in zs if hz - 6 < z < hz + 14)
    o2['occiput_wall'] = occ - rear
    o2['upperback_rear_x'] = min(prof[z][1] for z in zs if 105 < z < 135)
    o2['buttock_rear_x'] = min(prof[z][1] for z in zs if 70 < z < 95)
    return o2


def front(f, cfg='a'):
    d = load(f); m = meta(d, 'm_%s_f%d_front' % (cfg, f)); M = mask(m['name']); o, b, fc = bones(f)
    s = side(f, cfg) if 'm_%s_f%d_left' % (cfg, f) in [x['name'] for x in d['meta']] else None
    o3 = {}
    c0 = wcol(m, 0.0, 1)
    def W(z):
        v = zrow(m, z); cols = np.where(M[v])[0]; return (cols.max() - cols.min() + 1) * S if len(cols) else 0
    def CW(z, y=None):
        v = zrow(m, z); r = run_at(M[v], wcol(m, b['pelvis'][1] if y is None else y, 1)); return (r[1] - r[0] + 1) * S if r else 0
    zgh = (b['upperarm_l'][2] + b['upperarm_r'][2]) / 2
    o3['width_shoulder_top(GH+4)'] = W(zgh + 4)
    zz = np.arange(zgh - 15, zgh + 4, 0.2); ww = [W(z) for z in zz]; i = int(np.argmax(ww))
    o3['width_max_deltoid'] = ww[i]; o3['width_max_deltoid_z'] = zz[i] - FLOOR
    # sleeve at mid upper arm: 2 x (outer edge - bone axis), both sides
    for sd in 'lr':
        mid = (b['upperarm_' + sd] + b['lowerarm_' + sd]) / 2; v = zrow(m, mid[2]); cols = np.where(M[v])[0]
        edge_y = [colw(m, c, 1) for c in (cols.min(), cols.max())]
        ey = min(edge_y) if sd == 'l' else max(edge_y)  # her left = -y
        o3['sleeve_mid_est_' + sd] = 2 * abs(ey - mid[1])
        r = run_at(M[v], wcol(m, mid[1], 1)); o3['arm_run_mid_' + sd] = (r[1] - r[0] + 1) * S if r else 0
    if s:
        o3['width_at_bust'] = W(s['bust_z'] + FLOOR); o3['central_at_bust'] = CW(s['bust_z'] + FLOOR)
        mz = s['menton_z']
        o3['neck_w_2.5'] = CW(mz - 2.5, 0.0); o3['neck_w_5'] = CW(mz - 5.0, 0.0)
    # waist: min central-run width z 85-112 ; hips: max central run z 70-92
    zz = np.arange(85, 112, 0.5); cw = [CW(z) for z in zz]; i = int(np.argmin(cw))
    o3['waist_w'] = cw[i]; o3['waist_z'] = zz[i] - FLOOR
    zz2 = np.arange(65, 92, 0.5); hw = [CW(z) for z in zz2]; j = int(np.argmax(hw))
    o3['hip_w'] = hw[j]; o3['hip_z'] = zz2[j] - FLOOR
    # legs (her left leg = -y side)
    tl, cl, fl = b['thigh_l'], b['calf_l'], b['foot_l']
    mt = (tl + cl) / 2; o3['thigh_w_mid_l'] = CW(mt[2], mt[1]); o3['knee_w_l'] = CW(cl[2], cl[1])
    o3['calf_w_max_l'] = max(CW(z, cl[1] + (fl[1] - cl[1]) * (cl[2] - z) / (cl[2] - fl[2])) for z in np.arange(cl[2] - 16, cl[2] - 4, 0.5))
    o3['hem_w_l(z12)'] = CW(12.0 + FLOOR, fl[1])
    # crotch: highest row with a background gap at y = 0 between the legs
    u0 = wcol(m, (tl[1] + b['thigh_r'][1]) / 2, 1); col = M[:, u0]
    v = zrow(m, 40.0)
    while v > 0 and not col[v]: v -= 1
    o3['crotch_z_clothed'] = rowz(m, v) - FLOOR
    # hand-to-thigh gap (palm level = hand z - 6, and min over hand z-14..hand z)
    for sd in 'lr':
        h = b['hand_' + sd]; gaps = []
        for z in np.arange(h[2] - 14, h[2] + 0.1, 0.5):
            v = zrow(m, z); rr = runs(M[v]); uh = wcol(m, h[1], 1)
            ri = [k for k, r in enumerate(rr) if r[0] - 3 <= uh <= r[1] + 3]
            if not ri: continue
            k = ri[0]
            # neighbour toward the centre line
            if wcol(m, 0, 1) > uh: nb = rr[k + 1] if k + 1 < len(rr) else None; g = (nb[0] - rr[k][1] - 1) * S if nb else None
            else: nb = rr[k - 1] if k > 0 else None; g = (rr[k][0] - nb[1] - 1) * S if nb else None
            gaps.append((round(z - h[2], 1), g))
        gv = [g for _, g in gaps if g is not None]
        o3['hand_thigh_gap_' + sd] = (min(gv) if gv else 0.0, max(gv) if gv else 0.0, dict(gaps).get(-6.0))
    return o3


if __name__ == '__main__':
    out = {}
    for f in (0, 150, 240):
        o, b, fc = bones(f); out['bones_f%d' % f] = o
        out['side_a_f%d' % f] = side(f, 'a'); out['front_a_f%d' % f] = front(f, 'a')
    out['side_b_f150'] = side(150, 'b'); out['front_b_f150'] = front(150, 'b')
    def rnd(x):
        if isinstance(x, dict): return {k: rnd(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)): return [rnd(v) for v in x]
        if isinstance(x, (float, np.floating)): return round(float(x), 2)
        return x
    out = rnd(out)
    json.dump(out, open(os.path.join(D, 'a15_measures.json'), 'w'), indent=1)
    for k, v in out.items():
        print(k, json.dumps({kk: vv for kk, vv in v.items() if kk != 'head_axes'}))
