"""clothdump.py: Blender -b --factory-startup -P clothdump.py -- IN.blend MESH OUT.json : cloth points (cm, Unreal axes) with their joint weights, for clear.py"""
import bpy,sys,json
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); o=bpy.data.objects[A[1]]; n=[g.name for g in o.vertex_groups]
json.dump(dict(V=[[v.co.x*100,-v.co.y*100,v.co.z*100] for v in o.data.vertices],W=[[(n[g.group],round(g.weight,4)) for g in v.groups if g.weight>.002] for v in o.data.vertices]),open(A[2],'w')); print('Q dumped',len(o.data.vertices))
