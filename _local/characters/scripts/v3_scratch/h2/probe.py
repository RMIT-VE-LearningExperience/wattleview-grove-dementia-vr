# Motion probe step. G_READ = frame label to record now (or None); G_NEXT = frame to set after the read (or None).
# Reads world positions of bones on the R3N Body (pose from the previous call) into G_PROBE[label], then sets the next frame.
import unreal, sys, json
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
BONES = ['head', 'neck_01', 'spine_05', 'clavicle_l', 'clavicle_r', 'hand_l', 'hand_r', 'pelvis']
if 'G_PROBE' not in globals():
    G_PROBE = {}
_a = animtest.actor('R3N')
_B = [s for s in _a.get_components_by_class(unreal.SkeletalMeshComponent) if s.get_name() == 'Body'][0]
_msg = []
if G_READ is not None:
    _rec = {}
    for _b in BONES:
        _p = _B.get_socket_location(_b)
        _rec[_b] = [round(_p.x, 3), round(_p.y, 3), round(_p.z, 3)]
    _r = _B.get_socket_rotation('head')
    _rec['head_rot'] = [round(_r.roll, 3), round(_r.pitch, 3), round(_r.yaw, 3)]
    G_PROBE[G_READ] = _rec
    _msg.append('read %s head %s rot %s' % (G_READ, _rec['head'], _rec['head_rot']))
    with open(G_PROBE_FILE, 'w') as _f:
        json.dump(G_PROBE, _f)
if G_NEXT is not None:
    # set_frame alone in a later call changes the time, not the pose: rebuild with use_seq in the same call.
    import v3
    v3.use_seq(G_ANIM)
    animtest.set_frame(G_NEXT)
    _msg.append('set %s' % G_NEXT)
print('\n'.join(_msg))
