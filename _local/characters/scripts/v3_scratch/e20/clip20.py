# E20 copy of e14/clip14e.py (unchanged).
# E14 copy of h14/clip14.py: GAR adds H4_Footwear. Nothing else changed.
# C14 copy of h6/clip_h6.py (2026-11-24) with a SHOT table in place of the single START/END camera.
# Render recipe (H9): G_FACE_MODE='anim'; exec(h9/face_mode.py); then in ONE call set
#   G_MAKE_SEQ=False; G_RUN=...; G_OUTD=...; G_FRAMES=[...]; G_TICKS=3; G_WARM=16; G_RESTORE=True
#   exec(open(r'.../v3_scratch/h14/clip14.py').read())
# Poll: <G_OUTD>/progress.json   Stop early: import builtins; builtins.CLIP_STOP=True
#
# ---------------- camera convention ----------------
# World: Maria faces +X, her right is +Y (component yaw -90). Floor top z 6.055 (C14), sole z 6.005.
# az: camera = aim + dist*(cos az, sin az) (horizontal). az 0 = in front of her. az NEGATIVE shows HER LEFT side
#     (the clip_h6 comment says the opposite and is wrong).
# dist: horizontal cm from the aim point to the camera.
# side: cm, parallel shift of camera AND aim along the camera right axis; positive = she moves RIGHT in frame.
# Two camera modes, chosen per key dict:
#   ABSOLUTE (dict has 'aim_z'): aim = (ax, ay, aim_z) world (ax, ay default 0, 0 = her standing axis),
#            camera z = cam_z (absolute world z). Used for shots 1 and 2.
#   EYE (dict has 'aim_dz'): as clip_h6: aim = mid-eye point + (0, 0, aim_dz), camera z = eye z + cam_dz. Shot 3.
# Shot: dict(first, last, hfov, ease in ('linear','smoothstep','easeout'), start={...}, end={...}).
# Frame f uses the shot with first <= f <= last, t = (f - first) / (last - first), eased; START/END keys lerp.
# The capture HFOV is set per frame; at the end the capture FOV, location and rotation go back to what they were
# (FOV 19 in the end state) and the primitive render mode goes back to scene primitives.
import unreal, sys, os, math, json, time, traceback, builtins
S = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts'
sys.path.insert(0, S)
import animtest, v3, studio

SHOTS = [
    # Shot 1: full figure, head to feet, slow push-in.
    dict(first=0, last=95, hfov=30.0, ease='linear',
         start=dict(az=-25.0, dist=625.0, aim_z=83.0, cam_z=100.0, side=10.0),
         end=dict(az=-20.0, dist=600.0, aim_z=83.0, cam_z=100.0, side=10.0)),
    # Shot 2: three-quarter figure (mid-thigh up), same side as shots 1 and 3 (B14 option B:
    # from her right side, az +20..+12, the wall behind her is outside the H5_Backdrop pool = black).
    dict(first=96, last=183, hfov=22.0, ease='linear',
         start=dict(az=-14.0, dist=524.0, aim_z=112.0, cam_z=115.0, side=6.0),
         end=dict(az=-8.0, dist=524.0, aim_z=112.0, cam_z=115.0, side=6.0)),
    # Shot 3: close portrait on the v3b side (v3b END is the end key).
    dict(first=184, last=311, hfov=19.0, ease='easeout',
         start=dict(az=-26.0, dist=198.0, aim_dz=-4.0, cam_dz=-3.7, side=1.2),
         end=dict(az=-8.0, dist=180.0, aim_dz=-3.0, cam_dz=-3.0, side=0.0)),
]
SHOTS = globals().get('G_SHOTS14', SHOTS)  # not G_SHOTS: the F14 G_SHOTS global persists in the editor
CAMOPT = dict(dof=False, fstop=2.8, focus_offset=0.0)  # DOF BROKEN in UE 5.7 SceneCapture here (H3): keep off
RUN = globals().get('G_RUN', 'test')
FRAMES = list(globals().get('G_FRAMES', range(12)))
TICKS = int(globals().get('G_TICKS', 3))
WARM = int(globals().get('G_WARM', 16))
OUTROOT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips'
OUTD = globals().get('G_OUTD') or os.path.join(OUTROOT, RUN)
GAR = tuple(l for l in ('H4_Trousers', 'H4_Blouse', 'H4_Cardigan', 'H4_Footwear') if animtest.actor(l))  # E14: + footwear
LSPATH = '/Game/_Local/Clip/LS_Clip24'
ANIM = '/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k'
PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')
EYES = ('FACIAL_L_Eye', 'FACIAL_R_Eye')
SOLE_Z = 6.005
W, H = 1920, 1080


def make_seq():
    ea = unreal.EditorAssetLibrary
    if ea.does_asset_exist(LSPATH):
        ls = unreal.load_asset(LSPATH)
    else:
        ls = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            'LS_Clip24', '/Game/_Local/Clip', unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
        ls.set_display_rate(unreal.FrameRate(24, 1))
        ls.set_playback_start(0); ls.set_playback_end(312)
        bnd = ls.add_possessable(animtest.actor('AnimDriver'))
        tr = bnd.add_track(unreal.MovieSceneSkeletalAnimationTrack)
        sec = tr.add_section(); sec.set_range(0, 312)
        p = sec.get_editor_property('params'); p.set_editor_property('animation', unreal.load_asset(ANIM))
        sec.set_editor_property('params', p)
        ea.save_asset(LSPATH, only_if_is_dirty=False)
    unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(ls)
    return ls


def ease(u, mode):
    u = min(max(u, 0.0), 1.0)
    if mode == 'smoothstep':
        return u * u * (3 - 2 * u)
    if mode == 'easeout':
        return 1.0 - (1.0 - u) * (1.0 - u)
    return u


def eye_point(face):
    ps = [face.get_socket_location(b) for b in EYES]
    if not builtins.all([face.does_socket_exist(b) for b in EYES]):
        h = face.get_socket_location('head'); return unreal.Vector(h.x + 9, h.y, h.z + 9), False
    return unreal.Vector((ps[0].x + ps[1].x) / 2, (ps[0].y + ps[1].y) / 2, (ps[0].z + ps[1].z) / 2), True


def shot_for(f):
    for n, s in enumerate(SHOTS):
        if s['first'] <= f <= s['last']:
            return n, s
    return len(SHOTS) - 1, SHOTS[-1]


def camera(f, eye):
    n, sh = shot_for(f)
    span = float(max(sh['last'] - sh['first'], 1))
    u = ease((f - sh['first']) / span, sh['ease'])
    k = {key: sh['start'][key] + (sh['end'][key] - sh['start'][key]) * u for key in sh['start']}
    r = math.radians(k['az'])
    sd = k.get('side', 0.0)
    fx, fy = -math.cos(r), -math.sin(r)          # view direction (horizontal)
    ox, oy = sd * fy, -sd * fx                    # = -side * camera-right (right = (-fy, fx))
    if 'aim_z' in k:
        aim = unreal.Vector(k.get('ax', 0.0) + ox, k.get('ay', 0.0) + oy, k['aim_z'])
        cz = k['cam_z']
    else:
        aim = unreal.Vector(eye.x + ox, eye.y + oy, eye.z + k['aim_dz'])
        cz = eye.z + k['cam_dz']
    loc = unreal.Vector(aim.x + k['dist'] * math.cos(r), aim.y + k['dist'] * math.sin(r), cz)
    return loc, aim, k, n, sh['hfov']


def project(loc, aim, hfov, p):
    """Pinhole projection (look-at, no roll) -> (x, y) as fractions of the frame (0..1, y down)."""
    d = [aim.x - loc.x, aim.y - loc.y, aim.z - loc.z]
    L = math.sqrt(sum(c * c for c in d)); fw = [c / L for c in d]
    rt = [-fw[1], fw[0], 0.0]; rl = math.sqrt(rt[0] ** 2 + rt[1] ** 2); rt = [c / rl for c in rt]
    up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]]
    v = [p.x - loc.x, p.y - loc.y, p.z - loc.z]
    zc = sum(a * b for a, b in zip(v, fw)); xc = sum(a * b for a, b in zip(v, rt)); yc = sum(a * b for a, b in zip(v, up))
    th = math.tan(math.radians(hfov / 2.0)); tv = th * H / float(W)
    return 0.5 + 0.5 * xc / (zc * th), 0.5 - 0.5 * yc / (zc * tv)


def set_dof(comp, focus):
    pp = comp.get_editor_property('post_process_settings')
    pp.set_editor_property('override_depth_of_field_fstop', True)
    pp.set_editor_property('depth_of_field_fstop', float(CAMOPT['fstop']))
    pp.set_editor_property('override_depth_of_field_focal_distance', True)
    pp.set_editor_property('depth_of_field_focal_distance', float(focus))
    comp.set_editor_property('post_process_settings', pp)


class Driver(object):
    def __init__(self):
        self.i = 0; self.phase = 0; self.wait = 0; self.t0 = time.time(); self.times = []; self.log = []
        self.a = animtest.actor('R3N')
        sk = {c.get_name(): c for c in self.a.get_components_by_class(unreal.SkeletalMeshComponent)}
        self.face = sk['Face']; self.body = sk['Body']
        self.cap = animtest.actor('Studio_Capture'); self.comp = self.cap.capture_component2d
        self.cap0 = (self.cap.get_actor_location(), self.cap.get_actor_rotation(), self.comp.get_editor_property('fov_angle'))
        pp = self.comp.get_editor_property('post_process_settings')
        self.orig = {n: pp.get_editor_property(n) for n in (
            'override_depth_of_field_fstop', 'depth_of_field_fstop',
            'override_depth_of_field_focal_distance', 'depth_of_field_focal_distance')}
        self.grooms = [g for g in self.a.get_components_by_class(unreal.GroomComponent) if g.groom_asset]
        self.comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
        self.comp.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
        self.comp.clear_show_only_components()
        for c in (sk['Body'], sk['Face']): self.comp.show_only_component(c)
        for g in self.grooms: self.comp.show_only_component(g)
        for lab in GAR:
            ga = animtest.actor(lab)
            if ga: self.comp.show_only_component(ga.skeletal_mesh_component)
        for p in PANELS:
            pa = animtest.actor(p)
            if pa: self.comp.show_only_component(pa.static_mesh_component)
        self.ngrooms = len(self.grooms)
        if not os.path.isdir(OUTD): os.makedirs(OUTD)
        self.frames_meta = []
        self.write('running')

    def write(self, status, err=None):
        spf = (sum(self.times) / len(self.times)) if self.times else None
        d = dict(status=status, run=RUN, done=self.i, total=len(FRAMES), ticks=TICKS, warm=WARM,
                 sec_per_frame=spf, wall=time.time() - self.t0, grooms=self.ngrooms, error=err,
                 frames=self.frames_meta[-3:])
        with open(os.path.join(OUTD, 'progress.json'), 'w') as f: json.dump(d, f, indent=1)
        if status != 'running':
            with open(os.path.join(OUTD, 'frames_meta.json'), 'w') as f: json.dump(self.frames_meta, f, indent=1)

    def finish(self, status, err=None):
        try:
            unreal.unregister_slate_post_tick_callback(builtins.CLIP_HANDLE)
        except Exception:
            pass
        builtins.CLIP_HANDLE = None
        try:
            self.comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
            self.comp.clear_show_only_components()
            pp = self.comp.get_editor_property('post_process_settings')
            for n, v in self.orig.items(): pp.set_editor_property(n, v)
            self.comp.set_editor_property('post_process_settings', pp)
            self.comp.set_editor_property('fov_angle', 19.0)
            self.cap.set_actor_location_and_rotation(self.cap0[0], self.cap0[1], False, False)
            if globals().get('G_RESTORE', True):
                ls = unreal.load_asset('/Game/_Local/AnimTest/LS_V3Proof')
                unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(ls)
                unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(150)
        except Exception:
            err = (err or '') + '\nrestore: ' + traceback.format_exc()
        self.write(status, err)

    def measures(self, loc, aim, hfov):
        """Frame fractions (y down) of the hair top, the sole, the hands and the lowest cardigan point."""
        top = max(unreal.SystemLibrary.get_component_bounds(g)[0].z + unreal.SystemLibrary.get_component_bounds(g)[1].z
                  for g in self.grooms) if self.grooms else None
        hd = self.face.get_socket_location('head')
        out = dict(hair_top_z=round(top, 2) if top else None)
        ys = []
        if top:
            ys.append(('hair_top', project(loc, aim, hfov, unreal.Vector(hd.x, hd.y, top))))
        for b in ('ball_l', 'ball_r', 'foot_l', 'foot_r'):
            p = self.body.get_socket_location(b)
            ys.append((b + '_sole', project(loc, aim, hfov, unreal.Vector(p.x, p.y, SOLE_Z))))
        for b in ('hand_l', 'hand_r', 'middle_03_l', 'middle_03_r'):
            if self.body.does_socket_exist(b):
                ys.append((b, project(loc, aim, hfov, self.body.get_socket_location(b))))
        ca = animtest.actor('H4_Cardigan')
        if ca:
            o, e, _ = unreal.SystemLibrary.get_component_bounds(ca.skeletal_mesh_component)
            out['cardigan_bottom_z'] = round(o.z - e.z, 2)
            ys.append(('cardigan_bottom', project(loc, aim, hfov, unreal.Vector(0.0, 0.0, o.z - e.z))))
        out['proj'] = {n: [round(x, 4), round(y, 4)] for n, (x, y) in ys}
        return out

    def tick(self, dt):
        try:
            if getattr(builtins, 'CLIP_STOP', False):
                builtins.CLIP_STOP = False; self.finish('stopped'); return
            f = FRAMES[self.i]
            if self.phase == 0:
                self.ts = time.time()
                unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(int(f))
                unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
                self.phase = 1; self.wait = 0
                return
            self.wait += 1
            if self.wait < TICKS:
                return
            eye, ok = eye_point(self.face)
            loc, aim, k, n, hfov = camera(f, eye)
            focus = math.sqrt((loc.x - eye.x) ** 2 + (loc.y - eye.y) ** 2 + (loc.z - eye.z) ** 2) + CAMOPT['focus_offset']
            if CAMOPT.get('dof'):
                set_dof(self.comp, focus)
            animtest.shoot(os.path.join(OUTD, 'f_%04d.png' % f), loc, aim, hfov, warm=WARM)
            self.times.append(time.time() - self.ts)
            m = dict(f=f, shot=n + 1, hfov=hfov, eye=[round(eye.x, 3), round(eye.y, 3), round(eye.z, 3)], eyes_ok=ok,
                     az=round(k['az'], 2), dist=round(k['dist'], 1), side=round(k.get('side', 0.0), 2),
                     cam=[round(loc.x, 2), round(loc.y, 2), round(loc.z, 2)], aim=[round(aim.x, 2), round(aim.y, 2), round(aim.z, 2)],
                     focus=round(focus, 1), sec=round(self.times[-1], 3))
            try:
                m.update(self.measures(loc, aim, hfov))
            except Exception:
                m['measure_error'] = traceback.format_exc()[-300:]
            self.frames_meta.append(m)
            self.i += 1; self.phase = 0
            if self.i >= len(FRAMES):
                self.finish('done')
            else:
                self.write('running')
        except Exception:
            self.finish('error', traceback.format_exc())


if getattr(builtins, 'CLIP_HANDLE', None):
    print('a driver is already running; not started')
else:
    if globals().get('G_MAKE_SEQ', True):
        make_seq()
    studio.prepare()
    builtins.CLIP_STOP = False
    builtins.CLIP_DRV = Driver()
    builtins.CLIP_HANDLE = unreal.register_slate_post_tick_callback(builtins.CLIP_DRV.tick)
    print('started', RUN, len(FRAMES), 'frames, ticks', TICKS, 'warm', WARM)
