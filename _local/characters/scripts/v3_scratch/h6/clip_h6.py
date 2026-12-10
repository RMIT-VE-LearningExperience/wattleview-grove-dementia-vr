# H6 copy of h5/clip_render_h5.py (unchanged logic; used for proof frames 0/156/311 with G_OUTD).
# Maria clip render driver (H3, 2026-11-24). Tick-driven: one MCP call starts it, it runs on Slate post-tick.
# Start (one execute_python call):
#   G_RUN='full'; G_FRAMES=list(range(312)); G_TICKS=3; G_WARM=16
#   exec(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/clip_render.py').read())
# Poll: _local/characters/clips/<G_RUN>/progress.json   Stop early: import builtins; builtins.CLIP_STOP=True
# Needs: LS_Clip24 (/Game/_Local/Clip/LS_Clip24, 24 fps, AnimDriver + RT_AS_RelaxedIdle_R3_v3k) open in Sequencer
# (G_MAKE_SEQ=True creates/opens it). Clip frame i = sequence frame i = anim time i/24 s exactly (no sub-frame needed).
# At the end it restores Studio_Capture (show-only list off, DOF overrides as found) and reopens LS_V3Proof at frame 150.
import unreal, sys, os, math, json, time, traceback, builtins
S = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts'
sys.path.insert(0, S)
import animtest, v3, studio

# ---------------- camera table (director edits this) ----------------
# az: 0 = frontal (+X, her face), negative = her right side. dist cm from the aim point (horizontal).
# aim_dz: aim point z relative to the eye point. cam_dz: camera z relative to the eye point.
CAM = {
    # H5 tight portrait (tuned by test shots, see H5_state.md)
    # phase 3 (tighter): was start -35/258/-7.7/-4/2, end -8/192/-3.8/-3/0
    'start': dict(az=-38.0, dist=212.0, aim_dz=-4.5, cam_dz=-4.0, side=2.0),
    'end':   dict(az=-8.0,  dist=180.0, aim_dz=-3.0, cam_dz=-3.0, side=0.0),
    'hfov': 19.0,          # horizontal FOV deg, constant (dolly in, no zoom)
    'dof': False,          # True = SceneCapture DOF override. BROKEN in UE 5.7 here: frames come out as tiled garbage (H3)
    'fstop': 2.8,
    'focus_offset': 0.0,   # cm added to the measured camera-to-eyes distance
    'ease': 'smoothstep',  # over the whole clip
    'n_clip': 312,         # clip length in frames (24 fps)
}
CAM = globals().get('G_CAM', CAM)
RUN = globals().get('G_RUN', 'test')
FRAMES = list(globals().get('G_FRAMES', range(12)))
TICKS = int(globals().get('G_TICKS', 3))
WARM = int(globals().get('G_WARM', 16))
OUTROOT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips'
OUTD = globals().get('G_OUTD') or os.path.join(OUTROOT, RUN)
GAR = ('H4_Trousers', 'H4_Blouse', 'H4_Cardigan')
LSPATH = '/Game/_Local/Clip/LS_Clip24'
ANIM = '/Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3k'
PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')
EYES = ('FACIAL_L_Eye', 'FACIAL_R_Eye')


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


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def eye_point(face):
    ps = [face.get_socket_location(b) for b in EYES]
    if not builtins.all([face.does_socket_exist(b) for b in EYES]):
        h = face.get_socket_location('head'); return unreal.Vector(h.x + 9, h.y, h.z + 9), False
    return unreal.Vector((ps[0].x + ps[1].x) / 2, (ps[0].y + ps[1].y) / 2, (ps[0].z + ps[1].z) / 2), True


def camera(i, eye):
    s = ease(i / float(CAM['n_clip'] - 1))
    k = {key: CAM['start'][key] + (CAM['end'][key] - CAM['start'][key]) * s for key in CAM['start']}
    r = math.radians(k['az'])
    # H5: 'side' cm = parallel shift of camera AND aim; positive = she moves right in frame
    sd = k.get('side', 0.0)
    fx, fy = -math.cos(r), -math.sin(r)          # view direction
    ox, oy = sd * fy, -sd * fx                    # = -side * camera-right (right = (-fy, fx))
    aim = unreal.Vector(eye.x + ox, eye.y + oy, eye.z + k['aim_dz'])
    loc = unreal.Vector(aim.x + k['dist'] * math.cos(r), aim.y + k['dist'] * math.sin(r), eye.z + k['cam_dz'])
    return loc, aim, k


def set_dof(comp, focus):
    pp = comp.get_editor_property('post_process_settings')
    pp.set_editor_property('override_depth_of_field_fstop', True)
    pp.set_editor_property('depth_of_field_fstop', float(CAM['fstop']))
    pp.set_editor_property('override_depth_of_field_focal_distance', True)
    pp.set_editor_property('depth_of_field_focal_distance', float(focus))
    comp.set_editor_property('post_process_settings', pp)


class Driver(object):
    def __init__(self):
        self.i = 0; self.phase = 0; self.wait = 0; self.t0 = time.time(); self.times = []; self.log = []
        self.a = animtest.actor('R3N')
        sk = {c.get_name(): c for c in self.a.get_components_by_class(unreal.SkeletalMeshComponent)}
        self.face = sk['Face']
        self.drv = animtest.actor('AnimDriver').skeletal_mesh_component
        cap = animtest.actor('Studio_Capture'); self.comp = cap.capture_component2d
        pp = self.comp.get_editor_property('post_process_settings')
        self.orig = {n: pp.get_editor_property(n) for n in (
            'override_depth_of_field_fstop', 'depth_of_field_fstop',
            'override_depth_of_field_focal_distance', 'depth_of_field_focal_distance')}
        grooms = [g for g in self.a.get_components_by_class(unreal.GroomComponent) if g.groom_asset]
        self.comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
        self.comp.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
        self.comp.clear_show_only_components()
        for c in (sk['Body'], sk['Face']): self.comp.show_only_component(c)
        for g in grooms: self.comp.show_only_component(g)
        for lab in GAR:  # H5: garments in the show-only list
            ga = animtest.actor(lab)
            if ga: self.comp.show_only_component(ga.skeletal_mesh_component)
        for p in PANELS:
            pa = animtest.actor(p)
            if pa: self.comp.show_only_component(pa.static_mesh_component)
        self.ngrooms = len(grooms)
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
            if globals().get('G_RESTORE', True):
                ls = unreal.load_asset('/Game/_Local/AnimTest/LS_V3Proof')
                unreal.LevelSequenceEditorBlueprintLibrary.open_level_sequence(ls)
                unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(150)
        except Exception:
            err = (err or '') + '\nrestore: ' + traceback.format_exc()
        self.write(status, err)

    def tick(self, dt):
        try:
            if getattr(builtins, 'CLIP_STOP', False):
                builtins.CLIP_STOP = False; self.finish('stopped'); return
            f = FRAMES[self.i]
            if self.phase == 0:
                self.ts = time.time()
                unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(int(f))
                # without this the pose never moves inside the post-tick callback (H3 probe)
                unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
                self.phase = 1; self.wait = 0
                return
            self.wait += 1
            if self.wait < TICKS:
                return
            eye, ok = eye_point(self.face)
            loc, aim, k = camera(f, eye)
            focus = math.sqrt((loc.x - eye.x) ** 2 + (loc.y - eye.y) ** 2 + (loc.z - eye.z) ** 2) + CAM['focus_offset']
            if CAM.get('dof'):
                set_dof(self.comp, focus)
            animtest.shoot(os.path.join(OUTD, 'f_%04d.png' % f), loc, aim, CAM['hfov'], warm=WARM)
            self.times.append(time.time() - self.ts)
            self.frames_meta.append(dict(f=f, eye=[round(eye.x, 3), round(eye.y, 3), round(eye.z, 3)], eyes_ok=ok,
                                         az=round(k['az'], 2), dist=round(k['dist'], 1), focus=round(focus, 1),
                                         sec=round(self.times[-1], 3)))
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
