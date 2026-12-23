import unreal,studio
a=studio.find_actor('Enzo_Q'); P=unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE
for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
    for x in('spine_05','neck_01','neck_02','head'): t=c.get_socket_transform(x,P); w=c.get_socket_location(x); print(c.get_name(),x,'T %.2f S %.3f q %.3f %.3f %.3f w %.1f %.1f %.1f'%(t.translation.x,t.scale3d.x,t.rotation.x,t.rotation.y,t.rotation.z,w.x,w.y,w.z))
