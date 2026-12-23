"""Place an assembled MetaHuman Blueprint in the studio and print its mesh size. run(name)."""
import unreal, traceback
import studio


def full_detail(a):
    """Show LOD 0. A scene capture uses the LOD of the far editor viewport,
    so without this the capture shows a very simple mesh (found 2026-12-22)."""
    for c in a.get_components_by_class(unreal.LODSyncComponent):
        c.set_editor_property('forced_lod', 0)
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        c.set_forced_lod(1)


def run(name, new_studio=True):
    try:
        if new_studio:
            studio.build()
        cls = unreal.EditorAssetLibrary.load_blueprint_class('/Game/MetaHumans/%s/BP_%s' % (name, name))
        old = studio.find_actor(name)
        if old:
            unreal.EditorLevelLibrary.destroy_actor(old)
        a = unreal.EditorLevelLibrary.spawn_actor_from_class(
            cls, unreal.Vector(0, 0, 0), unreal.Rotator(roll=0, pitch=0, yaw=-90))
        a.set_actor_label(name)
        s = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
        for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
            m = c.get_skinned_asset()
            print('MESH', c.get_name(), m.get_name() if m else None,
                  'LOD verts', [s.get_num_verts(m, i) for i in range(s.get_lod_count(m))] if m else '')
        for c in a.get_components_by_class(unreal.GroomComponent):
            g = c.get_editor_property('groom_asset')
            print('GROOM', c.get_name(), g.get_name() if g else None)
        full_detail(a)
    except Exception:
        print(traceback.format_exc())
