"""Round 3 cardigan: sewn flat pattern pieces, Blender cloth sim on the body (CPU).
Stage 'sim'   : pattern -> placement -> sewing + gravity -> weld -> OUT_DIR/_work/Cardigan_sim.blend
Stage 'finish': rib hem, front/neck band, rib cuffs, buttons, seam grooves, UVs, material -> Maria_CardiganSewn
Run: blender -b -P make_cardigan_sewn.py -- [--body PATH] [--stage sim|finish|all] [--frames 90] [--bake]"""
import bpy, bmesh, math, os, sys, time, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G
import sewn as S

A = G.args()
STAGE = A.get("stage", "all")
T0 = time.time()
WORK = os.path.join(G.OUT_DIR, "_work")
os.makedirs(WORK, exist_ok=True)
SIM_BLEND = os.path.join(WORK, "Cardigan_sim.blend")
SIM_JSON = os.path.join(WORK, "Cardigan_sim.json")

G.reset_scene()
body, L = G.load_body(A.get("body"))
CY = L["cy"]
LU, LF = L["len_up_l"], L["len_fo_l"]
SLEEVE_END = LU + LF - 0.012      # finished cuff edge 1.2 cm short of the wrist joint: back of the wrist half visible
CUFF_LEN = 0.055
S_CUFF = SLEEVE_END - CUFF_LEN    # knit sleeve ends here, the rib cuff is added in 'finish'
Z0 = 0.775                        # knit body hem (rib hem 5 cm below -> ~0.725, a little below the hip line)
HEM_BAND = 0.05


def build_pattern():
    con = S.Contour(body, L)
    Hb = con.half_perimeter(L["bust_z"])
    Hh = con.half_perimeter(0.80)
    gq = Hb / 2 + 0.004                   # contour already carries ~+0.11 m ease over the bust girth
    gh = max(gq, Hh / 2 + 0.006)
    G.log("contour half perimeters bust %.3f hip %.3f -> quarter bust %.3f hem %.3f (girth %.3f / %.3f)"
          % (Hb, Hh, gq, gh, gq * 4, gh * 4))
    Yu = 1.075 - Z0
    Xnp, Ynp_f, Xsp, Ysp_f = float(A.get('xnp', 0.062)), 0.515, float(A.get('xsp', 0.175)), 0.49
    Ynp_b, Ysp_b, Xsp_b = 0.50, 0.465, float(A.get('xsp', 0.175)) + 0.008
    Yv = 1.045 - Z0
    xc = 0.0
    # ---- front (wearer's left, +x); right is the mirror
    ah_f = S.bez((gq, Yu), (Xsp + 0.012, Yu), (Xsp, Yu + 0.06), (Xsp, Ysp_f))
    vline = S.bez((Xnp, Ynp_f), (Xnp - 0.01, Ynp_f - 0.08), (xc + 0.3 * (Xnp - xc), Yv + 0.6 * (Ynp_f - Yv) - 0.08),
                  (xc, Yv))
    # ---- back
    ah_b = S.bez((gq, Yu), (Xsp_b + 0.012, Yu), (Xsp_b, Yu + 0.07), (Xsp_b, Ysp_b))
    neck_b = S.bez((Xnp, Ynp_b), (Xnp * 0.5, Ynp_b - 0.016), (-Xnp * 0.5, Ynp_b - 0.016), (-Xnp, Ynp_b))
    # ---- sleeve
    Rl = S.arm_radius_table(body, L, "l")
    Wt = min(0.38, max(0.35, 2 * math.pi * (min(0.058, Rl(0.13)) + 0.024)))
    Wb = min(0.26, max(0.225, 2 * math.pi * (Rl(S_CUFF) + 0.02)))
    G.log("arm radius s=0.05 %.3f 0.13 %.3f 0.25 %.3f cuff %.3f" % (Rl(0.05), Rl(0.13), Rl(0.25), Rl(S_CUFF)))
    Ycb = (S_CUFF - 0.09) * 1.06
    ah_len = S.plen(ah_f) + S.plen(ah_b)

    def cap(hc):
        f = S.bez((0, Ycb + hc), (-0.22 * Wt, Ycb + hc), (-0.30 * Wt, Ycb + 0.18 * hc), (-Wt / 2, Ycb))
        b = S.bez((Wt / 2, Ycb), (0.30 * Wt, Ycb + 0.18 * hc), (0.22 * Wt, Ycb + hc), (0, Ycb + hc))
        return f, b
    lo, hi = 0.03, 0.20
    for _ in range(40):
        hc = (lo + hi) / 2
        f, b = cap(hc)
        if S.plen(f) + S.plen(b) < ah_len + 0.015:
            lo = hc
        else:
            hi = hc
    cap_f, cap_b = cap(hc)
    G.log("sleeve W top %.3f bottom %.3f, underarm length %.3f, cap height %.3f (cap %.3f vs armhole %.3f)"
          % (Wt, Wb, Ycb, hc, S.plen(cap_f) + S.plen(cap_b), ah_len))
    n = lambda *polys: max(S.count(p) for p in polys)
    hem_f = S.line((xc, 0), (gh, 0))
    ss_f = S.line((gh, 0), (gq, Yu))
    sh_f = S.line((Xsp, Ysp_f), (Xnp, Ynp_f))
    cf = S.line((xc, Yv), (xc, 0))
    sh_b = S.line((Xsp_b, Ysp_b), (Xnp, Ynp_b))
    C = dict(ss=n(ss_f), ah=n(ah_f, cap_f), sh=n(sh_f, sh_b), cf=n(cf))
    Cb_ah = n(ah_b, cap_b)
    front = dict(segs=[("hem", hem_f), ("ss", ss_f), ("ah", ah_f), ("sh", sh_f), ("v", vline), ("cf", cf)],
                 counts=C)
    back = dict(segs=[("hem", S.line((-gh, 0), (gh, 0))),
                      ("ss_l", ss_f),
                      ("ah_l", ah_b),
                      ("sh_l", S.line((Xsp_b, Ysp_b), (Xnp, Ynp_b))),
                      ("neck", neck_b),
                      ("sh_r", S.line((-Xnp, Ynp_b), (-Xsp_b, Ysp_b))),
                      ("ah_r", [Vector((-p.x, p.y)) for p in reversed(ah_b)]),
                      ("ss_r", S.line((-gq, Yu), (-gh, 0)))],
                counts=dict(ss_l=C["ss"], ss_r=C["ss"], ah_l=Cb_ah, ah_r=Cb_ah, sh_l=C["sh"], sh_r=C["sh"],
                            hem=2 * S.count(hem_f)))
    ua = S.line((Wb / 2, 0), (Wt / 2, Ycb))
    sleeve = dict(segs=[("cuff", S.line((-Wb / 2, 0), (Wb / 2, 0))),
                        ("ua_r", ua),
                        ("cap_b", cap_b),
                        ("cap_f", cap_f),
                        ("ua_l", S.line((-Wt / 2, Ycb), (-Wb / 2, 0)))],
                  counts=dict(ua_r=n(ua), ua_l=n(ua), cap_b=Cb_ah, cap_f=C["ah"]))
    geo = dict(gq=gq, gh=gh, Yu=Yu, Ycb=Ycb, hc=hc, Wt=Wt, Wb=Wb, Yv=Yv)
    return con, Rl, front, back, sleeve, geo


def place_torso(con, side, front_piece):
    """side +1 wearer's left, -1 right. Pattern (X, Y) -> point near the body."""
    y_top = 0.022

    def f(v):
        X, Y = abs(v.x), v.y
        sx = side if front_piece else (1 if v.x >= 0 else -1)
        z = Z0 + Y
        zz = min(z, 1.225)
        Af = con.front_arc(zz)
        Hz = con.half_perimeter(zz)
        gq = GEO["gq"]
        if front_piece:
            a = min(1.0, X / gq) * Af
        else:
            a = Hz - min(1.0, X / gq) * (Hz - Af)
        p = con.at_arc(zz, a)
        p = Vector((p.x * sx, p.y, z))
        w = min(1.0, max(0.0, (z - 1.15) / 0.11))
        w = w * w * (3 - 2 * w)
        yt = y_top - 0.012 if front_piece else y_top + 0.012
        p.y = p.y + (yt - p.y) * w
        return p
    return f


def place_sleeve(Rl, s_):
    gq = GEO

    def f(v):
        X, Y = v.x, v.y
        Ycb, hc, Wt, Wb = GEO["Ycb"], GEO["hc"], GEO["Wt"], GEO["Wb"]
        if Y <= Ycb:
            t = Y / Ycb
            s = S_CUFF + (0.09 - S_CUFF) * t
            W = Wb + (Wt - Wb) * t
        else:
            t = (Y - Ycb) / hc
            s = 0.09 - 0.12 * t
            W = Wt
        a = 2 * math.pi * (X + W / 2) / W
        c, d, ref, b = S.arm_frame(L, s_, s)
        r = max(W / (2 * math.pi), min(0.058, Rl(max(0.0, s))) + 0.013)
        return c + (ref * math.cos(a) + b * math.sin(a)) * r
    return f


def stage_sim():
    global GEO
    con, Rl, front, back, sleeve, GEO = build_pattern()
    g = S.Garment("CardiganSim")
    pf_l = S.Piece("front_l", front["segs"], front["counts"])
    pf_r = S.Piece("front_r", front["segs"], front["counts"], mirror=True)
    pb = S.Piece("back", back["segs"], back["counts"])
    psl = S.Piece("sleeve_l", sleeve["segs"], sleeve["counts"])
    psr = S.Piece("sleeve_r", sleeve["segs"], sleeve["counts"])
    g.add(pf_l, place_torso(con, 1, True))
    g.add(pf_r, place_torso(con, -1, True))
    g.add(pb, place_torso(con, 1, False))
    g.add(psl, place_sleeve(Rl, "l"))
    g.add(psr, place_sleeve(Rl, "r"))
    for side, sl in (("l", "sleeve_l"), ("r", "sleeve_r")):
        fp = "front_" + side
        g.sew((fp, "ss"), ("back", "ss_" + side), reverse_b=(side == "r"))
        g.sew((fp, "sh"), ("back", "sh_" + side), reverse_b=(side == "r"))
        g.sew((fp, "ah"), (sl, "cap_f"), reverse_b=True)
        g.sew(("back", "ah_" + side), (sl, "cap_b"), reverse_b=(side == "r"))
        g.sew((sl, "ua_r"), (sl, "ua_l"), reverse_b=True)
    g.sew(("front_l", "cf"), ("front_r", "cf"))
    ob = g.build()
    G.log("cloth verts %d faces %d seams %d pairs" % (len(ob.data.vertices), len(ob.data.polygons),
                                                     sum(len(a) for a, _ in g.seams)))
    # start gaps
    gmax, gmean = g.seam_gap()
    G.log("start seam gap max %.3f mean %.3f" % (gmax, gmean))
    g.push_out(body, clear=0.012)
    # pins: sleeve cuff seam ring (keeps the sleeves on the forearm while the seams close)
    pin = {}
    for sl in ("sleeve_l", "sleeve_r"):
        for i in g.segv[(sl, "cuff")]:
            pin[i] = 1.0
    if A.get("save_start"):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, "Cardigan_start.blend"))
    frames = int(A.get("frames", 90))
    g.simulate([(body, 0.008)], frames=frames, pin=pin, mass=float(A.get("mass", 0.25)), tension=15.0,
               compression=float(A.get("comp", 4.0)), shear=5.0, bending=float(A.get("bend", 2.0)),
               quality=int(A.get("quality", 10)), self_col=not A.get("noself"), sew_force=float(A.get("sew", 8.0)),
               grav_on=(25, 45), thickness=0.005)
    gmax, gmean = g.seam_gap()
    G.log("end seam gap max %.4f mean %.4f" % (gmax, gmean))
    # stretch check vs pattern
    me = ob.data
    st = []
    flat = g.flat_after
    fe = set(k for p in me.polygons for k in p.edge_keys)
    st_p = {pn: [] for pn in g.piece_names}
    for e in me.edges:
        a, b = e.vertices
        if e.key not in fe:
            continue
        l0 = (flat[a] - flat[b]).length
        if l0 > 1e-6:
            st.append((me.vertices[a].co - me.vertices[b].co).length / l0)
            st_p[g.piece_of[a]].append(st[-1])
    G.log("strain by piece (p50/p99):")
    for pn in g.piece_names:
        ss = sorted(st_p[pn]); G.log("  %s %.3f %.3f" % (pn, ss[len(ss)//2], ss[len(ss)*99//100]))
    st.sort()
    G.log("edge strain p1 %.3f p50 %.3f p99 %.3f max %.3f" % (st[len(st) // 100], st[len(st) // 2],
                                                            st[len(st) * 99 // 100], st[-1]))
    g.weld()
    # pieces that were welded keep KnitUV per corner; save seam vertex set + geo
    with open(SIM_JSON, "w") as fh:
        json.dump(dict(geo=GEO, gap_max=gmax, gap_mean=gmean,
                       strain=[st[len(st) // 100], st[len(st) // 2], st[len(st) * 99 // 100], st[-1]],
                       pieces=g.piece_names), fh)
    bpy.data.objects.remove(body)
    G.select_only(ob)
    bpy.ops.wm.save_as_mainfile(filepath=SIM_BLEND)
    G.log("SIM DONE %.0fs -> %s" % (time.time() - T0, SIM_BLEND))


stage_sim()      # stage 2 is make_cardigan_sewn_finish.py (own Blender run)
