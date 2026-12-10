# H10 blouse colour variant: component override on H4_Blouse slots 0 and 1 (slot 2 = MI_H6_BlouseButton, untouched).
# G_BL = 'A' (MI_H8_Blouse_A) | 'C1' | 'C2' | 'C3' (MI_H10_Blouse_C*)
import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
D = '/Game/_Local/Garments/v12/Mat/'
MI = {'A': D + 'MI_H8_Blouse_A', 'C1': D + 'MI_H10_Blouse_C1', 'C2': D + 'MI_H10_Blouse_C2', 'C3': D + 'MI_H10_Blouse_C3'}
c = animtest.actor('H4_Blouse').skeletal_mesh_component
m = unreal.load_asset(MI[globals().get('G_BL', 'A')])
for i in (0, 1):
    c.set_material(i, m)
print('H4_Blouse slots', [x.get_name() if x else None for x in c.get_materials()])
