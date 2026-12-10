# H11: head/neck table + checks from ue_poses/pose_f*.json (offline, no editor).
import json, glob, math, os, sys
D = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/garments/v14/ue_poses'


def q2e(q):  # UE FQuat -> FRotator (deg), same formula as FQuat::Rotator
    x, y, z, w = q
    sp = z * x - w * y
    yaw = math.degrees(math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))
    pitch = math.degrees(math.asin(max(-1, min(1, 2 * sp))))
    roll = math.degrees(math.atan2(-2 * (w * x + y * z), 1 - 2 * (x * x + y * y)))
    return roll, pitch, yaw


def qang(a, b):
    d = abs(sum(i * j for i, j in zip(a, b)))
    return math.degrees(2 * math.acos(min(1.0, d)))


rows = []
ref = {}
for p in sorted(glob.glob(os.path.join(D, 'pose_f*.json'))):
    d = json.load(open(p))
    comps = {c['owner'] + '.' + c['component']: c for c in d['components']}
    body = [c for k, c in comps.items() if k.endswith('.Body')][0]
    card = [c for k, c in comps.items() if k.startswith('H4_Cardigan')][0]
    bb = {b['name']: b for b in body['bones']}
    cb = {b['name']: b for b in card['bones']}
    if not ref: ref = {'neck_01': bb['neck_01']['quat'], 'head': bb['head']['quat']}
    # max cardigan-vs-body bone difference (cm) over shared bones
    md = max(math.dist(cb[n]['loc'], bb[n]['loc']) for n in cb if n in bb)
    cam = d['camera']
    rows.append((d['frame'], bb['neck_01']['quat'], bb['head']['quat'], qang(ref['head'], bb['head']['quat']),
                 md, len(card['bones']), len(body['bones']), cam['component_world']['loc'], cam['fov_angle_deg_horizontal']))
print('| frame | neck_01 quat (x,y,z,w) | head quat (x,y,z,w) | head angle vs f0 (deg) | max card-body bone diff (cm) |')
print('|---|---|---|---|---|')
for r in rows:
    print('| %d | %s | %s | %.2f | %.3f |' % (r[0], ', '.join('%.4f' % v for v in r[1]), ', '.join('%.4f' % v for v in r[2]), r[3], r[4]))
print()
for r in rows:
    print(r[0], 'bones card/body', r[5], r[6], 'cam', [round(v, 2) for v in r[7]], 'fov', r[8])
