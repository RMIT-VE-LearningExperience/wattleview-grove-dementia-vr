# F14 shot list. Full figure: span 180 cm (z -9..171 around aim z 81), 16:9.
# horizontal dist = 90 / (tan(hfov/2) * 9/16)
import math


def dfit(hfov, span=180.0):
    return round((span / 2.0) / (math.tan(math.radians(hfov / 2.0)) * 9.0 / 16.0), 1)


P = ('pelvis', 0.0, 0.0, 0.0)
G_SHOTS = []
# 2. full-figure views, HFOV 30, camera z 100, aim z 81
for az in (0, -35, 35, -90, 90, 180):
    G_SHOTS.append(dict(name='full_az%+04d' % az, f=0, aim=P, aim_z=81.0, az=az, dist=dfit(30), cam_z=100.0, hfov=30.0))
# 3. wide tests az -25
for h in (19, 30, 40):
    G_SHOTS.append(dict(name='wide_az-25_hfov%d' % h, f=0, aim=P, aim_z=81.0, az=-25, dist=dfit(h), cam_z=100.0, hfov=float(h)))
# 4. close views, frame 0
C = [
    ('hand_r_front', ('hand_r', 3, 0, -5), 0, 70, 8, 25),
    ('hand_r_3q', ('hand_r', 0, 0, -5), 40, 70, 8, 25),
    ('hand_l_front', ('hand_l', 3, 0, -5), 0, 70, 8, 25),
    ('hand_l_3q', ('hand_l', 0, 0, -5), -40, 70, 8, 25),
    ('feet_front', ('mid:ball_l,ball_r', -3, 0, 12), 0, 120, 22, 28),
    ('feet_3q_az-35', ('mid:ball_l,ball_r', -3, 0, 12), -35, 120, 22, 28),
    ('feet_3q_az+35', ('mid:ball_l,ball_r', -3, 0, 12), 35, 120, 22, 28),
    ('cardigan_hem_front', ('pelvis', 10, 0, -8), 0, 130, 10, 25),
    ('cuff_r', ('hand_r', 0, 0, 6), 60, 60, 10, 25),
    ('cuff_l', ('hand_l', 0, 0, 6), -60, 60, 10, 25),
]
for n, aim, az, d, cdz, h in C:
    G_SHOTS.append(dict(name=n, f=0, aim=aim, az=az, dist=d, cam_dz=cdz, hfov=float(h)))
G_SHOTS.append(dict(name='waistup_az-15', f=0, aim=P, aim_z=122.0, az=-15, dist=dfit(30, 98), cam_z=130.0, hfov=30.0))
for az, n in ((0, 'front'), (-90, 'side_az-90'), (90, 'side_az+90')):
    G_SHOTS.append(dict(name='trousers_' + n, f=0, aim=P, aim_z=50.0, az=az, dist=dfit(30, 112), cam_z=60.0, hfov=30.0))
# 5. motion check
for f in (0, 96, 192, 240, 311):
    G_SHOTS.append(dict(name='motion_f%03d' % f, f=f, aim=P, aim_z=81.0, az=-25, dist=dfit(30), cam_z=100.0, hfov=30.0))
    G_SHOTS.append(dict(name='motion_feet_f%03d' % f, f=f, aim=('mid:ball_l,ball_r', -3, 0, 12), az=-25, dist=120, cam_dz=22, hfov=28.0))
    G_SHOTS.append(dict(name='motion_hands_f%03d' % f, f=f, aim=P, aim_z=85.0, az=-25, dist=dfit(30, 70), cam_z=95.0, hfov=30.0))
