# E18 read-only bone dump of the leader body component (AnimDriver SkeletalMeshComponent0).
# exec after e18.py; then e18_dump_pose(f) (call p16_pose(f) in an earlier MCP call) and e18_dump_ref().
# Component space, cm, Unreal axes; quat = (x, y, z, w). Transforms compose child * parent (UE order).
import unreal, json, os, builtins
E18_BONE_OUT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/export/garments/v17'


def _t(t):
    l, q, s = t.translation, t.rotation, t.scale3d
    return dict(loc=[l.x, l.y, l.z], quat=[q.x, q.y, q.z, q.w], scale=[s.x, s.y, s.z])


def _lead():
    return builtins.E18_LEAD


def _names(L):
    n = L.get_num_bones()
    names = [str(L.get_bone_name(i)) for i in range(n)]
    par = [str(L.get_parent_bone(unreal.Name(x))) for x in names]
    return names, [None if p == 'None' else p for p in par]


def e18_dump_pose(f):
    L = _lead()
    lsl = unreal.LevelSequenceEditorBlueprintLibrary
    names, par = _names(L)
    bones = []
    for n, p in zip(names, par):
        bones.append(dict(name=n, parent=p, **_t(L.get_socket_transform(unreal.Name(n), unreal.RelativeTransformSpace.RTS_COMPONENT))))
    d = dict(frame=int(f), seq=lsl.get_current_level_sequence().get_path_name(), seq_time=lsl.get_current_time(),
             component=L.get_owner().get_actor_label() + '.' + L.get_name(), space='component, cm, UE axes, quat xyzw',
             component_to_world=_t(L.get_world_transform()), bones=bones)
    out = os.path.join(E18_BONE_OUT, 'ue_pose_v3n_f%d.json' % int(f))
    json.dump(d, open(out, 'w'), indent=0)
    h = {b['name']: b['loc'] for b in bones}
    return out, len(bones), d['seq_time'], [round(v, 3) for v in h['head']], [round(v, 3) for v in h['hand_r']]


def e18_dump_ref():
    L = _lead()
    names, par = _names(L)
    cs = {}
    bones = []
    for i, (n, p) in enumerate(zip(names, par)):
        loc = L.get_ref_pose_transform(i)
        cs[n] = unreal.MathLibrary.compose_transforms(loc, cs[p]) if p else loc
        bones.append(dict(name=n, parent=p, local=_t(loc), **_t(cs[n])))
    d = dict(component=L.get_owner().get_actor_label() + '.' + L.get_name(), mesh=L.get_skeletal_mesh_asset().get_path_name(),
             space='reference pose, component space (composed from local ref pose), cm, UE axes, quat xyzw', bones=bones)
    out = os.path.join(E18_BONE_OUT, 'ue_refpose.json')
    json.dump(d, open(out, 'w'), indent=0)
    return out, len(bones), [round(v, 3) for v in cs['head'].translation.to_tuple()] if hasattr(cs['head'].translation, 'to_tuple') else str(cs['head'].translation)
