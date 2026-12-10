"""Older wrist bruise (yellow-green, a little purple): back of the right wrist / distal forearm.
    python bruise_wrist.py <in.png> <out.png> u v strength length [seed]
"""
import sys
import bruise
# mostly yellow-green / olive, a small purple-brown centre (a bruise of about a week)
bruise.C_PURPLE = (-0.30, -0.36, -0.12)
bruise.C_BROWN = (-0.14, -0.12, -0.40)
bruise.C_RING = (-0.06, -0.01, -0.30)
a = sys.argv[1:]
bruise.main(a[0], a[1], *[float(x) for x in a[2:]])
