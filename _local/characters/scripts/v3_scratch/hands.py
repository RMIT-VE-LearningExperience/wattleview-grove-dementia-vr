import sys, math, unreal
sys.path.insert(0, r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts")
import v3, posture_bake as pb
OUTF = r"C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/hands.txt"
SRC = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3e"
DST = "/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3e_hands"
FING = ["index", "middle", "ring", "pinky"]
CURL = {"index": (12, 18, 10), "middle": (15, 22, 12), "ring": (18, 24, 12), "pinky": (20, 26, 12)}
out = []

def V(t): return (t[0], t[1], t[2])
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return pb._cross(a, b)
def norm(a): return pb._norm(a)
def perp(a, d): k = dot(a, d); return norm(tuple(x - k * y for x, y in zip(a, d)))
def ang(a, b, axis):
    c = max(-1, min(1, dot(a, b)))
    s = dot(cross(a, b), axis)
    return math.degrees(math.atan2(s, c))
def qrot(q, v): r = q.rotate_vector(unreal.Vector(*v)); return (r.x, r.y, r.z)

def plan(comp):
    bones = []
    for s in "lr":
        bones += ["lowerarm_" + s, "hand_" + s]
        for f in FING:
            bones += ["%s_%02d_%s" % (f, i, s) for i in (1, 2, 3)]
            bones += ["%s_metacarpal_%s" % (f, s)]
    ref = {}
    for b in bones:
        t = comp.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_WORLD)
        ref[b] = {"q": t.rotation, "p": V((t.translation.x, t.translation.y, t.translation.z))}
    a = math.radians(pb.BODY_YAW)
    r_body = (-math.sin(a), math.cos(a), 0.0)
    W = {}
    for s in "lr":
        P = lambda b: ref[b + "_" + s]["p"]
        d_f = norm(sub(P("hand"), P("lowerarm")))
        d_h = norm(sub(P("middle_01"), P("hand")))
        radial = perp(sub(P("index_01"), P("pinky_01")), d_h)
        palm = cross(d_h, radial) if s == "r" else cross(radial, d_h)
        # wrist: bring hand dir onto forearm dir
        ax_w = cross(d_h, d_f); sw = math.sqrt(dot(ax_w, ax_w))
        aw = math.degrees(math.asin(min(1, sw))) if sw > 1e-6 else 0.0
        Ww = pb._aa(norm(ax_w), aw) if sw > 1e-6 else unreal.Quat(0, 0, 0, 1)
        palm2 = qrot(Ww, palm)
        want = tuple(-c for c in r_body) if s == "r" else r_body
        tw = ang(perp(palm2, d_f), perp(want, d_f), d_f)
        Wt = pb._aa(d_f, tw)
        W["lowerarm_" + s] = Wt
        W["hand_" + s] = Ww
        out.append("%s wrist %.1f deg  twist %.1f deg  palm %s want %s" % (s, aw, tw, [round(x, 2) for x in palm], [round(x, 2) for x in want]))
        for f in FING:
            for i, deg in zip((1, 2, 3), CURL[f]):
                b = "%s_%02d_%s" % (f, i, s)
                nxt = "%s_%02d_%s" % (f, i + 1, s) if i < 3 else None
                d = norm(sub(ref[nxt]["p"], ref[b]["p"])) if nxt else norm(sub(ref[b]["p"], ref["%s_%02d_%s" % (f, i - 1, s)]["p"]))
                W[b] = pb._aa(norm(cross(d, palm)), deg)
    local = {b: ref[b]["q"].inversed() * w * ref[b]["q"] for b, w in W.items()}
    return local

def bake(local):
    ea = unreal.EditorAssetLibrary
    s0 = unreal.load_asset(SRC)
    if ea.does_asset_exist(DST):
        raise RuntimeError("dst exists")
    ea.duplicate_asset(SRC, DST)
    s = unreal.load_asset(DST)
    names = [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(s0)]
    n_out = 390
    data = {b: ([], [], []) for b in names}
    for f in range(n_out + 1):
        poses = unreal.AnimationLibrary.get_bone_poses_for_time(s0, names, f / 30.0, False)
        for b, tr in zip(names, poses):
            q = tr.rotation
            if b in local:
                q = q * local[b]
            d = data[b]; d[0].append(tr.translation); d[1].append(q); d[2].append(tr.scale3d)
    ctl = s.controller
    ctl.open_bracket(unreal.Text("v3e hands"), True)
    ctl.set_number_of_frames(unreal.FrameNumber(n_out), True)
    for b in names:
        ctl.set_bone_track_keys(b, data[b][0], data[b][1], data[b][2], True)
    ctl.close_bracket(True)
    ea.save_asset(DST, only_if_is_dirty=False)
    return DST

try:
    local = plan(v3.drv())
    missing = [b for b in local if b not in [str(x) for x in unreal.AnimationLibrary.get_animation_track_names(unreal.load_asset(SRC))]]
    out.append("missing tracks: %s" % missing)
    pb.STATUS["hands"] = "queued"
    holder = {}
    def tick(dt):
        unreal.unregister_slate_post_tick_callback(holder["h"])
        try:
            pb.STATUS["hands"] = "ok " + bake(local)
        except Exception:
            import traceback; pb.STATUS["hands"] = "error " + traceback.format_exc()
    holder["h"] = unreal.register_slate_post_tick_callback(tick)
    out.append("queued")
except Exception:
    import traceback; out.append(traceback.format_exc())
open(OUTF, "w").write("\n".join(out))
