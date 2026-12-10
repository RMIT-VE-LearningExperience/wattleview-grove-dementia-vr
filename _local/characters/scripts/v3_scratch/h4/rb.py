# H4 read-back of an imported garment. Global G_KIND. Prints verts, slots, bounds, skeleton, root bone scale. Saves if G_SAVE.
import unreal
NAME = '/Game/_Local/Garments/v11/SKM_Maria_%s_v11r16' % G_KIND
L = []
m = unreal.load_asset(NAME)
L.append('asset %s' % m.get_path_name())
L.append('skeleton %s' % m.get_editor_property('skeleton').get_path_name())
try:
    L.append('lod0 verts %d lods %d' % (m.get_num_vertices(0) if hasattr(m, 'get_num_vertices') else -1, m.get_lod_num() if hasattr(m, 'get_lod_num') else -1))
except Exception as e:
    L.append('verts err %r' % e)
try:
    sml = unreal.SkeletalMeshEditorSubsystem if hasattr(unreal, 'SkeletalMeshEditorSubsystem') else None
    if sml:
        ss = unreal.get_editor_subsystem(sml)
        L.append('ss verts %d' % ss.get_num_verts(m, 0))
except Exception as e:
    L.append('ss err %r' % e)
L.append('slots %s' % [(str(s.get_editor_property('material_slot_name')), s.get_editor_property('material_interface') and s.get_editor_property('material_interface').get_name()) for s in m.get_editor_property('materials')])
b = m.get_bounds()
L.append('bounds origin %s ext %s' % (b.origin, b.box_extent))
try:
    p = unreal.SkeletonModifier(); p.set_skeletal_mesh(m)
    pn = [str(n) for n in p.get_all_bone_names()]
    L.append('bones %d root %s scale %s' % (len(pn), pn[0], p.get_bone_transform(pn[0], False).scale3d))
    for n in ('pelvis', 'hand_l', 'head'):
        if n in pn: L.append('%s glob %s' % (n, p.get_bone_transform(n, True).translation))
except Exception as e:
    L.append('modifier err %r' % e)
if globals().get('G_SAVE'):
    L.append('save %s' % unreal.EditorAssetLibrary.save_asset(NAME, only_if_is_dirty=False))
print('\n'.join(L))
