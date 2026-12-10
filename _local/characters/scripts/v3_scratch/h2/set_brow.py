# Set scalar params G_BROW = {name: float} on every material of the R3N Eyebrows groom component (transient MIDs, no save).
# Originals (H2 read 2026-11-23): hairMelanin .25, hairRedness .25, WhiteAmount .70, LightAmount .60, Desat .10, OpacityNear 2.0 (mat0) / .8 (mat1).
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
_r = [a for a in eas.get_all_level_actors() if a.get_actor_label() == 'R3N'][0]
_g = [g for g in _r.get_components_by_class(unreal.GroomComponent) if g.get_name() == 'Eyebrows'][0]
_out = []
for _i in range(_g.get_num_materials()):
    _m = _g.get_material(_i)
    for _k, _v in G_BROW.items():
        _o = _m.get_scalar_parameter_value(_k)
        _m.set_scalar_parameter_value(_k, float(_v))
        _out.append('%d %s %.3f->%.3f' % (_i, _k, _o, _m.get_scalar_parameter_value(_k)))
print('\n'.join(_out))
