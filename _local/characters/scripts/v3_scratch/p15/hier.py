# P15: read-only dump of AnimDriver bone parents (for offline FK of keys_v3k).
import unreal, json, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
drv = animtest.actor('AnimDriver').skeletal_mesh_component
n = drv.get_num_bones()
names = [str(drv.get_bone_name(i)) for i in range(n)]
par = [str(drv.get_parent_bone(unreal.Name(b))) for b in names]
a = animtest.actor('AnimDriver'); t = a.get_actor_transform()
json.dump(dict(names=names, parent=par, anim=str(drv.get_editor_property('animation_data').anim_to_play.get_path_name()) if drv.get_editor_property('animation_data').anim_to_play else None,
               actor=[t.translation.x, t.translation.y, t.translation.z, t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w],
               comp_rel=str(drv.get_relative_transform())),
          open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/p15/hier.json', 'w'))
print(n, names[:3], par[:3])
