# G_LSET = {label: candelas}; sets spot intensities and prints old->new. N4-3 table: Key 168, Fill 60, Rim 48, N3_FillR 50, N3_Back 70.
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
_o = []
for _a in eas.get_all_level_actors():
    _l = _a.get_actor_label()
    if _l in G_LSET:
        _c = _a.get_component_by_class(unreal.LightComponentBase)
        _old = _c.intensity
        _c.set_intensity(float(G_LSET[_l]))
        _o.append('%s %.1f->%.1f' % (_l, _old, _c.intensity))
print('\n'.join(_o))
