# H8 blouse weave variant: component override on H4_Blouse slots 0 and 1 (slot 2 = MI_H6_BlouseButton, untouched).
# G_BL = '0' (MI_H5_Blouse, the standard) | 'A' (MI_H8_Blouse_A) | 'B' (MI_H8_Blouse_B)
import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
MI = {'0': '/Game/_Local/Garments/v11/Mat/MI_H5_Blouse',
      'A': '/Game/_Local/Garments/v12/Mat/MI_H8_Blouse_A',
      'B': '/Game/_Local/Garments/v12/Mat/MI_H8_Blouse_B'}
c = animtest.actor('H4_Blouse').skeletal_mesh_component
m = unreal.load_asset(MI[globals().get('G_BL', '0')])
for i in (0, 1):
    c.set_material(i, m)
print('H4_Blouse slots', [x.get_name() if x else None for x in c.get_materials()])
