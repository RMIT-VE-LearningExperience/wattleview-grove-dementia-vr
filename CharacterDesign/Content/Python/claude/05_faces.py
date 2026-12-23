"""Studio captures of character faces. Use through ue.sh:
import runpy; m=runpy.run_path('<this file>'); m['shot']('/Game/MetaHumans/Src/MariaElder_R3F','MariaElder_R3F')"""
import importlib, unreal, studio
OUT=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Captures/faces'
def shot(path,name,only=('front_face','three_quarter_face','profile_face'),keep=False,yaw=0.0):
    a=studio.place(path,name,yaw=yaw)
    r=studio.capture(name,name,OUT,only=only)
    if not keep: studio.remove(path,name)
    return r
