"""Two calls per face: put() places it and saves geometry + camera; snap() captures it when the skin has loaded, then removes it."""
import json, os, unreal, studio, vfit
OUT=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Captures/presets'
def put(name,path):
    a=studio.place(path,name,yaw=0.0)
    if not os.path.isfile(vfit.cache_path(name)): vfit.save(name,vfit.read(name))
    h=studio.head_point(a); os.makedirs(OUT,exist_ok=True)
    s=unreal.load_asset(path).get_editor_property('skin_settings').skin
    json.dump({'head':[h.x,h.y,h.z],'yaw':a.get_actor_rotation().yaw,'dist':95.0,'fov':20.0,'size':[1200,1500],
               'skin':[s.u,s.v,s.face_texture_index]},open(OUT+'/'+name+'.json','w'))
def snap(name,path,views=('front_face',)):
    r=studio.capture(name,name,OUT,only=views); studio.remove(path,name); return r
