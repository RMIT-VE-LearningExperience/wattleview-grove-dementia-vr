"""facedump.py (Unreal): dump(label,file) : the REAL face mesh of the placed person in the rest pose: vertices, triangles, UV, material -> json (person placed fresh, no pose)"""
import unreal,json,studio
Q=unreal.GeometryScript_MeshQueries; f=lambda p:(p[0] if isinstance(p,tuple) else p)
def dump(label,file):
    a=studio.find_actor(label); c=[c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Face'][0]; dm=unreal.DynamicMesh()
    unreal.GeometryScript_SceneUtils.copy_mesh_from_component(c,dm,unreal.GeometryScriptCopyMeshFromComponentOptions(),False)
    n=Q.get_num_triangle_i_ds(dm); V=[[p.x,p.y,p.z] for p in (f(Q.get_vertex_position(dm,i)) for i in range(Q.get_num_vertex_i_ds(dm)))]; T=[];U=[];M=[]
    for i in range(n):
        t=f(Q.get_triangle_indices(dm,i)); r=Q.get_triangle_u_vs(dm,0,i); r=[x for x in r if isinstance(x,unreal.Vector2D)]
        T.append([t.x,t.y,t.z]); U.append([[x.x,x.y] for x in r]); m=unreal.GeometryScript_Materials.get_triangle_material_id(dm,i); M.append(m[0] if isinstance(m,tuple) else m)
    names=[str(s) for s in c.get_material_slot_names()]; json.dump(dict(V=V,T=T,U=U,M=M,names=names),open(file,'w')); print('Q',label,len(V),n,len(U[0]),names)
