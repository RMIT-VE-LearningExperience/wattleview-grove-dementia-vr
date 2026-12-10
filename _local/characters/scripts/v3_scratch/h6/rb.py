# H6 read-back (copy of h4/rb.py, v12 path, + tris and normal options) of an imported garment. Global G_KIND. Prints verts, slots, bounds, skeleton, root bone scale. Saves if G_SAVE.
import unreal
NAME = '/Game/_Local/Garments/v12/SKM_Maria_%s_v12' % G_KIND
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
try:
    ss = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    L2 = ['tris %s' % (ss.get_num_tris(m, 0) if hasattr(ss, 'get_num_tris') else 'n/a')]
except Exception as e:
    L2 = ['tris err %r' % e]
try:
    ad = m.get_editor_property('asset_import_data')
    L2.append('normal_import %s tangents_mikk %s' % (ad.get_editor_property('normal_import_method'), ad.get_editor_property('normal_generation_method')))
except Exception as e:
    L2.append('import data err %r' % e)
print('\n'.join(L2))
try:
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    print('geoscript tris %d verts %d' % (dm.get_triangle_count(), unreal.GeometryScript_MeshQueries.get_vertex_count(dm)))
except Exception as e:
    print('geoscript err %r' % e)
