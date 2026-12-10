# N5: set params on R3N transient skin MIDs (slot 0). Globals:
#   G_SETS = [(which, kind, name, value)]  which in 'Body'|'Face'; kind in 's'|'v'|'t'; v value = (r,g,b,a); t value = asset path or None to skip
#   optional G_ACTOR (default 'R3N'), G_SHOT = (tag, views) to shoot after the set (same call)
import unreal, sys, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
_LS = []
try:
    _act = globals().get('G_ACTOR', 'R3N')
    for which, kind, name, val in G_SETS:
        c = [x for x in animtest.actor(_act).get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name() == which][0]
        m = c.get_materials()[0]
        if kind == 's':
            m.set_scalar_parameter_value(name, float(val)); _LS.append('%s %s=%s' % (which, name, m.get_scalar_parameter_value(name)))
        elif kind == 'v':
            m.set_vector_parameter_value(name, unreal.LinearColor(*val)); _LS.append('%s %s=%s' % (which, name, m.get_vector_parameter_value(name)))
        elif kind == 't':
            m.set_texture_parameter_value(name, unreal.load_asset(val)); _LS.append('%s %s=%s' % (which, name, m.get_texture_parameter_value(name).get_name()))
except Exception:
    _LS.append(traceback.format_exc())
print('\n'.join(_LS)[-1500:])
if globals().get('G_SHOT'):
    G_TAG, G_VIEWS = G_SHOT
    exec(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/n5/shot.py').read())
