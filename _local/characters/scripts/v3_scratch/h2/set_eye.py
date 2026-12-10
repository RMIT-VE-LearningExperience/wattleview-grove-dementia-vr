# Set eye MID values on R3N Face slots 3 and 4 (MID_MI_Eye_Left/Right_MHC_Editable_0). Transient, no save.
# G_EYE = {param: float or (r,g,b,a)}; prints the old and new values.
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
_r = [a for a in eas.get_all_level_actors() if a.get_actor_label() == 'R3N'][0]
_F = [s for s in _r.get_components_by_class(unreal.SkeletalMeshComponent) if s.get_name() == 'Face'][0]
_out = []
for _i in globals().get('G_SLOTS', (3, 4)):
    _m = _F.get_material(_i)
    for _k, _v in G_EYE.items():
        if isinstance(_v, (tuple, list)):
            _o = _m.get_vector_parameter_value(_k)
            _m.set_vector_parameter_value(_k, unreal.LinearColor(*_v))
            _n = _m.get_vector_parameter_value(_k)
            _out.append('%d %s (%.3f,%.3f,%.3f)->(%.3f,%.3f,%.3f)' % (_i, _k, _o.r, _o.g, _o.b, _n.r, _n.g, _n.b))
        else:
            _o = _m.get_scalar_parameter_value(_k)
            _m.set_scalar_parameter_value(_k, float(_v))
            _out.append('%d %s %.3f->%.3f' % (_i, _k, _o, _m.get_scalar_parameter_value(_k)))
print('\n'.join(_out))
