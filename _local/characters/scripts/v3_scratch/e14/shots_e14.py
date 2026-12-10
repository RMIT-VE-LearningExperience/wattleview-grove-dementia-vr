# E14 proof shot lists. Run in the editor after exec; sets G_SHOTS.
# part 'garm': collar front, her LEFT shoulder (az -), her RIGHT shoulder (az +), nape; + hem front, cuffs at f0/f240.
# part 'feet': front, three-quarter left, side at floor height, back at f0 and f240.
PART = globals().get('G_PART', 'garm')
G_SHOTS = []
if PART == 'garm':
    for f in (0, 156, 216, 240, 288, 296, 304, 311):
        G_SHOTS.append(dict(name='f%03d_collar_front' % f, f=f, aim=('mid:clavicle_l,clavicle_r', 4, 0, 3), az=0, dist=48, cam_dz=6, hfov=30.0))
        G_SHOTS.append(dict(name='f%03d_shoulder_left' % f, f=f, aim=('clavicle_l', 0, 0, 4), az=-75, dist=48, cam_dz=10, hfov=30.0))
        G_SHOTS.append(dict(name='f%03d_shoulder_right' % f, f=f, aim=('clavicle_r', 0, 0, 4), az=75, dist=48, cam_dz=10, hfov=30.0))
        G_SHOTS.append(dict(name='f%03d_nape' % f, f=f, aim=('neck_01', -2, 0, 0), az=180, dist=48, cam_dz=8, hfov=30.0))
    for f in (0, 240):
        G_SHOTS.append(dict(name='f%03d_hem_front' % f, f=f, aim=('pelvis', 10, 0, -8), az=0, dist=130, cam_dz=10, hfov=25.0))
        G_SHOTS.append(dict(name='f%03d_cuff_r' % f, f=f, aim=('hand_r', 0, 0, 6), az=60, dist=60, cam_dz=10, hfov=25.0))
        G_SHOTS.append(dict(name='f%03d_cuff_l' % f, f=f, aim=('hand_l', 0, 0, 6), az=-60, dist=60, cam_dz=10, hfov=25.0))
else:
    F = ('mid:ball_l,ball_r', -3, 0, 0)
    for f in (0, 240):
        G_SHOTS.append(dict(name='f%03d_feet_front' % f, f=f, aim=('mid:ball_l,ball_r', -3, 0, 8), az=0, dist=110, cam_dz=22, hfov=26.0))
        G_SHOTS.append(dict(name='f%03d_feet_3q_left' % f, f=f, aim=('mid:ball_l,ball_r', -3, 0, 8), az=-40, dist=110, cam_dz=22, hfov=26.0))
        G_SHOTS.append(dict(name='f%03d_feet_side_floor' % f, f=f, aim=F, aim_z=9.0, az=-90, dist=120, cam_z=8.0, hfov=20.0))
        G_SHOTS.append(dict(name='f%03d_feet_back' % f, f=f, aim=('mid:foot_l,foot_r', -6, 0, 0), aim_z=12.0, az=180, dist=110, cam_z=35.0, hfov=26.0))
