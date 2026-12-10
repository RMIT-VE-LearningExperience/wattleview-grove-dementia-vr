# F14 full-body proof driver (2026-11-24). Based on h11/pose11.py (same pose method: LS_Clip24 set_current_time +
# refresh, TICKS wait, animtest.shoot with WARM captures). Look-only: no asset or actor change except the
# Studio_Capture transform/FOV/show-only list (restored at the end to G_CAP0).
# Shot spec: dict(name, f, aim=('bone'|'mid:a,b'|'pelvis_xy', dx,dy,dz) or aim_z absolute via 'az_abs',
#                 az, dist (horizontal cm from aim), cam_z (absolute world z) or cam_dz (relative to aim), hfov)
# az: same as clip_h6: camera = aim + dist*(cos az, sin az). az 0 = in front of her (+X).
import unreal, sys, os, math, json, time, traceback, builtins
S = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts'
sys.path.insert(0, S)
import animtest, studio

OUTD = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/f14_fullbody'
SHOTS = globals().get('G_SHOTS', [])
TICKS = int(globals().get('G_TICKS', 3))
WARM = int(globals().get('G_WARM', 16))
GAR = ('H4_Trousers', 'H4_Blouse', 'H4_Cardigan')
PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')


def V(p):
    return [round(p.x, 2), round(p.y, 2), round(p.z, 2)]


class Driver(object):
    def __init__(self):
        self.frames = sorted(set(s['f'] for s in SHOTS))
        self.fi = 0; self.si = 0; self.phase = 0; self.wait = 0; self.t0 = time.time(); self.meta = []
        a = animtest.actor('R3N')
        sk = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}
        self.body = sk['Body']; self.face = sk['Face']
        cap = animtest.actor('Studio_Capture'); self.comp = cap.capture_component2d
        self.comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
        self.comp.clear_show_only_components()
        for c in a.get_components_by_class(unreal.PrimitiveComponent): self.comp.show_only_component(c)
        for lab in GAR: self.comp.show_only_component(animtest.actor(lab).skeletal_mesh_component)
        for p in PANELS: self.comp.show_only_component(animtest.actor(p).static_mesh_component)
        if not os.path.isdir(OUTD): os.makedirs(OUTD)
        self.write('running')

    def write(self, status, err=None):
        d = dict(status=status, done=len(self.meta), total=len(SHOTS), wall=time.time() - self.t0, error=err)
        with open(os.path.join(OUTD, 'progress.json'), 'w') as f: json.dump(d, f, indent=1)
        if status != 'running':
            with open(os.path.join(OUTD, 'shots_meta.json'), 'w') as f: json.dump(self.meta, f, indent=1)

    def finish(self, status, err=None):
        try: unreal.unregister_slate_post_tick_callback(builtins.CLIP_HANDLE)
        except Exception: pass
        builtins.CLIP_HANDLE = None
        try:
            self.comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
            self.comp.clear_show_only_components()
            c0 = globals().get('G_CAP0')
            if c0:
                self.comp.set_editor_property('fov_angle', c0['fov'])
                animtest.actor('Studio_Capture').set_actor_location_and_rotation(
                    unreal.Vector(*c0['loc']), unreal.Rotator(roll=0.0, pitch=c0['pitch'], yaw=c0['yaw']), False, False)
        except Exception:
            err = (err or '') + '\nrestore: ' + traceback.format_exc()
        self.write(status, err)

    def aim(self, s):
        kind, dx, dy, dz = s['aim']
        if kind.startswith('mid:'):
            a, b = kind[4:].split(',')
            p, q = self.body.get_socket_location(a), self.body.get_socket_location(b)
            p = unreal.Vector((p.x + q.x) / 2, (p.y + q.y) / 2, (p.z + q.z) / 2)
        else:
            p = self.body.get_socket_location(kind)
        z = s['aim_z'] if 'aim_z' in s else p.z + dz
        return unreal.Vector(p.x + dx, p.y + dy, z)

    def tick(self, dt):
        try:
            if getattr(builtins, 'CLIP_STOP', False):
                builtins.CLIP_STOP = False; self.finish('stopped'); return
            f = self.frames[self.fi]
            if self.phase == 0:
                unreal.LevelSequenceEditorBlueprintLibrary.set_current_time(int(f))
                unreal.LevelSequenceEditorBlueprintLibrary.refresh_current_level_sequence()
                self.todo = [s for s in SHOTS if s['f'] == f]
                self.phase = 1; self.wait = 0; return
            self.wait += 1
            if self.wait < TICKS: return
            s = self.todo.pop(0)
            for p in PANELS:
                pc = animtest.actor(p).static_mesh_component
                if s.get('nopanels'):
                    try: self.comp.remove_show_only_component(pc)
                    except Exception: pass
                else:
                    self.comp.show_only_component(pc)
            aim = self.aim(s); r = math.radians(s['az'])
            cz = s['cam_z'] if 'cam_z' in s else aim.z + s.get('cam_dz', 0.0)
            loc = unreal.Vector(aim.x + s['dist'] * math.cos(r), aim.y + s['dist'] * math.sin(r), cz)
            animtest.shoot(os.path.join(OUTD, s['name'] + '.png'), loc, aim, s['hfov'], warm=WARM)
            bones = {b: V(self.body.get_socket_location(b)) for b in ('ball_l', 'ball_r', 'foot_l', 'foot_r', 'hand_l', 'hand_r', 'head')}
            self.meta.append(dict(name=s['name'], f=f, az=s['az'], dist=s['dist'], hfov=s['hfov'], cam=V(loc), aim=V(aim), bones=bones))
            if not self.todo:
                self.fi += 1; self.phase = 0
                if self.fi >= len(self.frames): self.finish('done'); return
            self.write('running')
        except Exception:
            self.finish('error', traceback.format_exc())


if getattr(builtins, 'CLIP_HANDLE', None):
    print('a driver is already running; not started')
else:
    studio.prepare()
    builtins.CLIP_STOP = False
    builtins.CLIP_DRV = Driver()
    builtins.CLIP_HANDLE = unreal.register_slate_post_tick_callback(builtins.CLIP_DRV.tick)
    print('started', len(SHOTS), 'shots in', len(builtins.CLIP_DRV.frames), 'frames')
