"""look.py -- file.blend outprefix views res [pose deg]: test renders"""
import bpy,sys,math,numpy as np
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]; f,out,views,res=A[0],A[1],A[2].split(','),int(A[3]); pose=next((float(a[4:]) for a in A if a.startswith('pose')),0)
bpy.ops.wm.open_mainfile(filepath=f,load_ui=False); S=bpy.context.scene; O=bpy.data.objects
for _n in(['SkirtSim'] if 'skirt' in sys.argv else ['BodiceSim','Bodice']):
    if _n in O and 'Maria_Dress' not in O: O[_n].name='Maria_Dress'; O['Maria_Dress'].data.materials.append(bpy.data.materials.new('M_dress'))
M=bpy.data.materials; D='/path/to/CharacterDesign/garments/cardigan/s40dress/'
for o in list(O):
    if o.type in('LIGHT','CAMERA'): O.remove(o)
    elif o.type=='MESH': o.hide_render=o.name not in('Body','FaceHead','Maria_Dress'); o.hide_viewport=False
def nodes(m):
    m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; b=N('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0],N('ShaderNodeOutputMaterial').inputs[0]); return t,N,b
def plain(m,c,r): t,N,b=nodes(m); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
def fabric(m,name,rep):
    t,N,b=nodes(m); K=t.links.new; uv=N('ShaderNodeUVMap'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/rep,1/rep,1); K(uv.outputs[0],mp.inputs[0])
    def im(s,cs): x=N('ShaderNodeTexImage'); x.image=bpy.data.images.load(D+name+'_'+s+'.png',check_existing=True); x.image.colorspace_settings.name=cs; K(mp.outputs[0],x.inputs[0]); return x
    K(im('Colour','sRGB').outputs[0],b.inputs['Base Color']); nr=im('NormalDX','Non-Color'); sp=N('ShaderNodeSeparateColor'); K(nr.outputs[0],sp.inputs[0]); iv=N('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; K(sp.outputs[1],iv.inputs[1]); cm=N('ShaderNodeCombineColor'); K(sp.outputs[0],cm.inputs[0]); K(iv.outputs[0],cm.inputs[1]); K(sp.outputs[2],cm.inputs[2])
    nm=N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.8; K(cm.outputs[0],nm.inputs['Color']); K(nm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.88; b.inputs['Sheen Weight'].default_value=.12
import bmesh
fh=O['FaceHead']; bm=bmesh.new(); bm.from_mesh(fh.data); bad=[i for i,m in enumerate(fh.data.materials) if m and any(k in m.name for k in('Hide','occlusion','Eyelash','lacrimal'))]; bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.material_index in bad],context='FACES'); bm.to_mesh(fh.data)
sk=plain(M.new('sk'),(.50,.30,.215),.5); sk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.0
for n in('Body','FaceHead'):
    for s in O[n].material_slots:
        if s.material and ('Skin' in s.material.name) : s.material=sk
        elif s.material: 
            q=s.material.name; s.material=plain(M.new('x'),(.6,.58,.55) if 'Eye_' in q or 'Teeth' in q else (.05,.03,.02),.3)
if 'Maria_Dress' in O:
    for s in O['Maria_Dress'].material_slots:
        if 'clay' in A: s.material=plain(M.new('cl'),(.62,.58,.50),.8)
        else: fabric(s.material,'FloralDress',float(S.get('rep',.30)))
from mathutils.bvhtree import BVHTree
def bind_face(O):   # FaceHead has no weights in s40.blend: take them from FitBody (nearest surface)
    F,B=O['FaceHead'],O['FitBody']
    if len(F.vertex_groups): return
    for g in B.vertex_groups: F.vertex_groups.new(name=g.name)
    t=BVHTree.FromPolygons([v.co for v in B.data.vertices],[tuple(p.vertices) for p in B.data.polygons])
    for v in F.data.vertices:
        c,_,fi,_=t.find_nearest(v.co); W={}; tot=0
        for i in B.data.polygons[fi].vertices:
            k=1/((B.data.vertices[i].co-c).length+1e-5); tot+=k
            for g in B.data.vertices[i].groups: W[g.group]=W.get(g.group,0)+k*g.weight
        for g,w in W.items():
            if w/tot>1e-4: F.vertex_groups[g].add([v.index],w/tot,'REPLACE')
    m=F.modifiers.new('a','ARMATURE'); m.object=O['root']
if pose:
    bind_face(bpy.data.objects)
    r=O['root']; bpy.context.view_layer.objects.active=r
    for sd,sg in(('l',1),('r',-1)):
        pb=r.pose.bones['upperarm_'+sd]; h=pb.head.copy(); pb.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(sg*pose),4,'Y')@Matrix.Translation(-h)@pb.matrix
    bpy.context.view_layer.update()
if 'mask' in A:   # skin that the hide mask removes is really gone
    for n,png in(('Body','body.png'),('FaceHead','face.png')):
        ob=O[n]; im=bpy.data.images.load(D+png); W=im.size[0]; px=np.array(im.pixels[:]).reshape(W,W,4)[...,0]
        for s in ob.material_slots:
            pass
        t=sk.copy(); T=t.node_tree; bs=T.nodes['Principled BSDF']; x=T.nodes.new('ShaderNodeTexImage'); x.image=im; im.colorspace_settings.name='Non-Color'; T.links.new(x.outputs[0],bs.inputs['Alpha'])
        for s in ob.material_slots:
            if s.material==sk: s.material=t
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.36,.37,.38,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
c=Vector((0,-.03,1.1))
def L(p,e,z):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=z; o=O.new('l',l); S.collection.objects.link(o); o.location=c+Vector(p); o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
L((-1.5,-1.4,1.1),46,.6); L((1.8,-1.3,.2),7,1.4); L((.8,1.6,1.),24,.7); L((-1.2,1.6,.6),14,.7)
S.render.engine='BLENDER_EEVEE' if 'eevee' in A else 'CYCLES'
S.cycles.samples=40; S.cycles.use_denoising=True; S.cycles.device='CPU'; S.render.threads_mode='FIXED'; S.render.threads=6
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
V={'h':(20,(0,-.03,.62),2.4,.05,1.25),'tp':(150,(.08,.0,1.33),.8,.9,1.),'tl':(-10,(.09,-.02,1.32),.7,.5,1.),'f':(0,(0,-.03,.98),2.95,.05,1.25),'q':(35,(0,-.03,.98),2.95,.05,1.25),'s':(90,(0,-.03,.98),2.95,.05,1.25),'b':(180,(0,-.03,.98),2.95,.05,1.25),
 'w':(8,(0,-.03,1.17),2.1,.05,1.25),'wq':(-38,(0,-.03,1.17),2.1,.05,1.25),'wb':(180,(0,-.03,1.17),2.1,.05,1.25),'ws':(80,(0,-.03,1.17),2.1,.05,1.25),
 'n':(10,(0,-.08,1.24),1.0,.15,1.),'a':(62,(.10,-.03,1.20),1.0,.05,1.),'t':(20,(0,-.03,1.03),1.05,.10,1.),'bn':(195,(0,.0,1.24),1.0,.1,1.)}
for v in views:
    a,t,dd,h,asp=V[v]; cd=bpy.data.cameras.new('c'); cd.lens=85; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; co=O.new('c',cd); S.collection.objects.link(co); S.render.resolution_x=res; S.render.resolution_y=int(res*asp); t=Vector(t)
    d=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),h))*dd; co.location=t+d; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.filepath=out+'_'+v+'.png'; bpy.ops.render.render(write_still=True)
