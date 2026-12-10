# python probe_report.py <json> : ranges per bone (cm) and head rotation (deg) from the H2 motion probe.
import json, math, sys, itertools
d = json.load(open(sys.argv[1]))
fr = sorted(d, key=lambda k: int(k))
BONES = ['head', 'neck_01', 'spine_05', 'clavicle_l', 'clavicle_r', 'hand_l', 'hand_r', 'pelvis']


def quat(roll, pitch, yaw):
    # UE FRotator -> FQuat (same formula as FRotator::Quaternion)
    dr = math.pi / 360.0
    sp, cp = math.sin(pitch * dr), math.cos(pitch * dr)
    sy, cy = math.sin(yaw * dr), math.cos(yaw * dr)
    sr, cr = math.sin(roll * dr), math.cos(roll * dr)
    return (cr * sp * sy - sr * cp * cy, -cr * sp * cy - sr * cp * sy, cr * cp * sy - sr * sp * cy, cr * cp * cy + sr * sp * sy)


def ang(a, b):
    dot = abs(sum(x * y for x, y in zip(a, b)))
    return math.degrees(2 * math.acos(min(1.0, dot)))


def rotv(q, v):
    x, y, z, w = q
    # v' = q v q*
    ux, uy, uz = x, y, z
    dot_uv = ux * v[0] + uy * v[1] + uz * v[2]
    dot_uu = ux * ux + uy * uy + uz * uz
    cr = (uy * v[2] - uz * v[1], uz * v[0] - ux * v[2], ux * v[1] - uy * v[0])
    return tuple(2 * dot_uv * u + (w * w - dot_uu) * vv + 2 * w * c for u, vv, c in zip((ux, uy, uz), v, cr))


print('frames:', ', '.join(fr))
print('| bone | range x | range y | range z | max 3D span |')
print('|---|---|---|---|---|')
for b in BONES:
    P = [d[f][b] for f in fr]
    rx, ry, rz = [max(p[i] for p in P) - min(p[i] for p in P) for i in range(3)]
    span = max(math.dist(p, q) for p, q in itertools.combinations(P, 2))
    print('| %s | %.2f | %.2f | %.2f | %.2f |' % (b, rx, ry, rz, span))
Q = [quat(*d[f]['head_rot']) for f in fr]
mx = max(ang(a, b) for a, b in itertools.combinations(Q, 2))
# head bone local axes: report swing of each world-space axis as yaw/pitch of that axis
for name, ax in (('X', (1, 0, 0)), ('Y', (0, 1, 0)), ('Z', (0, 0, 1))):
    V = [rotv(q, ax) for q in Q]
    yaws = [math.degrees(math.atan2(v[1], v[0])) for v in V]
    pits = [math.degrees(math.asin(max(-1, min(1, v[2])))) for v in V]
    print('head axis %s: yaw range %.2f deg, pitch range %.2f deg' % (name, max(yaws) - min(yaws), max(pits) - min(pits)))
print('head max angle between any two samples: %.2f deg' % mx)
print('first vs last frame: head %.2f cm, rot %.2f deg' % (math.dist(d[fr[0]]['head'], d[fr[-1]]['head']), ang(Q[0], Q[-1])))
