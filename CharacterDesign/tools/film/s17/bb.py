import unreal
o=[]
for p in unreal.EditorAssetLibrary.list_assets('/Game/Fab/Modular_3D_hospital_environment',True):
    a=unreal.load_asset(p)
    if isinstance(a,unreal.StaticMesh):
        b=a.get_bounding_box(); o.append(p.split('/')[-1]+' '+str([round(v) for v in(b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z)])+' '+p.split('environment/')[1]+' '+str([m.material_interface.get_name() if m.material_interface else None for m in a.static_materials]))
open('/tmp/s17/bb.txt','w').write('\n'.join(o))
