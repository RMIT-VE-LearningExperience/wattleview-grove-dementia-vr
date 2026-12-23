"""render.py: quick look at the garments. Blender -b --factory-startup -P render.py -- file.blend OUTPREFIX [views 0,40,180,c]"""
import bpy,sys,math
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; f,out=A[:2]; views=(A[2] if len(A)>2 else '0,40,180,c').split(',')
bpy.ops.wm.open_mainfile(filepath=f,load_ui=False); S=bpy.context.scene; FB='/path/to/cast-review/Wardrobe/Study 05/Fabrics/'
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
for o in bpy.data.objects: o.hide_render=o.name in('FitBody','FaceRef','Cardigan'); o.hide_viewport=False
def fab(m,n,ru,rv,nk=1.0,tint=None):
    m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; K=t.links.new
    o=N('ShaderNodeOutputMaterial'); b=N('ShaderNodeBsdfPrincipled'); K(b.outputs[0],o.inputs[0]); uv=N('ShaderNodeUVMap'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/ru,1/rv,1); K(uv.outputs[0],mp.inputs[0])
    def im(s,cs):
        x=N('ShaderNodeTexImage'); x.image=bpy.data.images.load(FB+n+'_'+s+'.png',check_existing=True); x.image.colorspace_settings.name=cs; K(mp.outputs[0],x.inputs[0]); return x
    c=im('Colour','sRGB'); K(c.outputs[0],b.inputs['Base Color']); nr=im('NormalDX','Non-Color'); sp=N('ShaderNodeSeparateColor'); K(nr.outputs[0],sp.inputs[0]); iv=N('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; K(sp.outputs[1],iv.inputs[1]); cm=N('ShaderNodeCombineColor'); K(sp.outputs[0],cm.inputs[0]); K(iv.outputs[0],cm.inputs[1]); K(sp.outputs[2],cm.inputs[2])
    nm=N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=nk; K(cm.outputs[0],nm.inputs['Color']); K(nm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.9; b.inputs['Sheen Weight'].default_value=.25; b.inputs['Sheen Roughness'].default_value=.5
def plain(m,c,r=.5):
    m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF') or [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
M=bpy.data.materials
if '-clay' in A:
    for n in('M_cardigan','M_rib'): plain(M[n],(.42,.2,.22),.8)
else: fab(M['M_cardigan'],'Rose',.080,.064); fab(M['M_rib'],'Rib',.066,.0594)
plain(M['M_btn_c'],(.20,.075,.085),.32)
if 'M_btn_hole' in M: plain(M['M_btn_hole'],(.02,.008,.01),.8)
for n in('M_blouse','M_collar'): plain(M[n],(.75,.72,.64),.8)
for n in('M_trousers','M_waistband'): plain(M[n],(.03,.032,.04),.9)
sk=bpy.data.materials.new('sk'); plain(sk,(.5,.3,.22),.6)
for n in('Body','FaceHead'):
    for s in bpy.data.objects[n].material_slots: s.material=sk
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.35,.36,1)
c=Vector((0,-.03,1.0))
def L(p,e,z):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=z; o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=c+Vector(p); o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
L((-1.4,-1.2,1.0),40,.5); L((1.6,-1.2,.2),7,1.2); L((.6,1.6,1.0),25,.6)
S.render.engine='BLENDER_EEVEE'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.resolution_x=800; S.render.resolution_y=800
V4={'c':(12,(.03,-.1,.90),.95,.06),'cl':(75,(.33,-.09,.89),.7,.06),'n':(15,(0,-.08,1.15),.75,.35),'nb':(200,(0,.05,1.19),.75,.5)}
for v in views:
    cl=v.startswith('c'); cl=v in V4; a=V4[v][0] if cl else float(v); cd=bpy.data.cameras.new('c'); cd.lens=70; co=bpy.data.objects.new('c',cd); S.collection.objects.link(co)
    t=Vector(V4[v][1]) if cl else c; dd=V4[v][2] if cl else 1.9
    d=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),V4[v][3] if cl else .06))*dd; co.location=t+d; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.filepath=out+'_'+v+'.png'; bpy.ops.render.render(write_still=True)
