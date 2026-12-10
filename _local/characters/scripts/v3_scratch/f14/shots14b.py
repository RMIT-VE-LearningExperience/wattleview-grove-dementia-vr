# F14 batch B: back views and floor-level feet views (frame 0).
import math


def dfit(hfov, span=180.0):
    return round((span / 2.0) / (math.tan(math.radians(hfov / 2.0)) * 9.0 / 16.0), 1)


P = ('pelvis', 0.0, 0.0, 0.0)
F = ('mid:ball_l,ball_r', -3.0, 0.0, 0.0)
G_SHOTS = [
    # back view inside the back wall (wall at x=-300): dist 277 at HFOV 60
    dict(name='full_az+180_in', f=0, aim=P, aim_z=81.0, az=180, dist=dfit(60), cam_z=100.0, hfov=60.0),
    # back view at the normal HFOV 30 distance, wall panels removed from the show-only list
    dict(name='full_az+180_nopanels', f=0, aim=P, aim_z=81.0, az=180, dist=dfit(30), cam_z=100.0, hfov=30.0, nopanels=True),
    # floor-level feet views to measure the sole/floor gap
    dict(name='feet_floor_az-90', f=0, aim=F, aim_z=4.0, az=-90, dist=120.0, cam_z=3.0, hfov=20.0),
    dict(name='feet_floor_az+000', f=0, aim=F, aim_z=4.0, az=0, dist=120.0, cam_z=3.0, hfov=20.0),
]
