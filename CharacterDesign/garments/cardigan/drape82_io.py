"""drape82_io.py: Blender -b --factory-startup -P drape82_io.py -- out IN.blend X.npz | in IN.blend X.npz OUT.blend [PNGPREFIX] : takes Maria's trousers, body and slippers out for drape82_sim.py, and puts the settled points back (points, weights and UV stay)"""
import bpy,sys,math,numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[1],load_ui=False); O=bpy.data.objects; o=O['Trousers']; S=bpy.context.scene
def get(n):
    b=O[n]; me=b.data; me.calc_loop_triangles(); return np.array([(b.matrix_world@v.co)[:] for v in me.vertices]),np.array([t.vertices[:] for t in me.loop_triangles]),np.array([(b.matrix_world.to_3x3()@t.normal)[:] for t in me.loop_triangles])
if A[0]=='out':
    d={}
    for n,k in(('Trousers','T'),('FitBody','B'),('Maria_Shoes','S')): d[k+'V'],d[k+'F'],d[k+'N']=get(n)
    np.savez(A[2],**d); print('Q out',{k:v.shape for k,v in d.items()})
else:
    X=np.load(A[2])['X']; I=o.matrix_world.inverted()
    for i,p in enumerate(X): o.data.vertices[i].co=I@Vector(p)
    o.data.update(); bpy.ops.wm.save_as_mainfile(filepath=A[3],copy=True)
    if len(A)>4:
        S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(.35,.38,.5); sh.show_cavity=True; S.render.resolution_x=420; S.render.resolution_y=700
        for n in O.keys(): O[n].hide_render=n not in('Trousers','Maria_Shoes')
        cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=1.0
        for a in(0,40,90,180): r=math.radians(a); d=Vector((math.sin(r),-math.cos(r),0)); cam.location=d*3+Vector((0,-.02,.46)); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'{A[4]}_{a}.png'; bpy.ops.render.render(write_still=True)
