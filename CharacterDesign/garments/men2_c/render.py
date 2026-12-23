"""render.py: Blender -b --factory-startup -P render.py -- FILE.blend OUTPREFIX views [clay] [rest] : pictures of the dressed man, arms down.
views: 0 40 90 180 (degrees, full figure), t0 t40 t90 t180 (upper body), n n40 nb (collar), s s90 sb sl (shoes), h (hem), e (elbow), ub"""
import bpy,sys,os,math,json,numpy as np
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]; HERE=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); S=bpy.context.scene; O=bpy.data.objects; out=A[1]; views=A[2].split(','); clay='clay' in A
arm=[o for o in O if o.type=='ARMATURE'][0]; H=arm.data.bones['head'].head_local.z; k=H/1.697
MJ=json.load(open(HERE+'/materials.json')) if os.path.exists(HERE+'/materials.json') else {}
if 'rest' not in A:
    P=np.load(HERE+'/work/%s_pose.npz'%os.path.basename(A[0]).split('_')[0].split('.')[0].lower()); names=[str(x) for x in P['bones']]; arm.data.pose_position='POSE'
    I=arm.matrix_world.inverted()
    for n,R,T in zip(names,P['R'],P['T']):   # delta matrices of the armature space
        M=Matrix([[*R[i],T[i]] for i in range(3)]+[[0,0,0,1]]); arm.pose.bones[n].matrix_basis=Matrix()
    if 'HP' in P.files: h=O['FaceHead']; mi=h.matrix_world.inverted(); [setattr(h.data.vertices[int(a)],'co',mi@__import__('mathutils').Vector(map(float,q))) for a,q in zip(P['hi'],P['HP'])]
    done=set()
    def walk(b):
        i=names.index(b.name); R,T=P['R'][i],P['T'][i]; M=Matrix([[*map(float,R[j]),float(T[j])] for j in range(3)]+[[0,0,0,1]]); want=(I@M@arm.matrix_world)@b.bone.matrix_local
        if b.parent: q=names.index(b.parent.name); Mp=Matrix([[*map(float,P['R'][q][j]),float(P['T'][q][j])] for j in range(3)]+[[0,0,0,1]]); pw=(I@Mp@arm.matrix_world)@b.parent.bone.matrix_local; b.matrix_basis=(b.parent.bone.matrix_local.inverted()@b.bone.matrix_local).inverted()@pw.inverted()@want
        else: b.matrix_basis=b.bone.matrix_local.inverted()@want
        for c in b.children: walk(c)
    for b in arm.pose.bones:
        if not b.parent: walk(b)
hd=O['FaceHead']; 
for i,s in enumerate(hd.material_slots): 
    if s.material and 'Skin_Head_UI_LOD0' not in s.material.name: s.material=bpy.data.materials.get('hid') or bpy.data.materials.new('hid')
if not hd.vertex_groups:   # the head goes with neck_01, neck_02 and head by height, only for the picture
    pass
def nodes(m): m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); b=N('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0],o.inputs[0]); return t,N,t.links.new,b
def plain(m,c,r=.6): t,N,K,b=nodes(m); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return b
for m in bpy.data.materials:
    q=MJ.get(m.name)
    if clay and m.name.startswith('M_') or (m.name.startswith('M_') and not q): plain(m,(.35,.36,.38),.8); continue
    if not q: continue
    t,N,K,b=nodes(m); b.inputs['Roughness'].default_value=q.get('roughness',.85); tint=q.get('tint',[1,1,1]); b.inputs['Base Color'].default_value=(*tint,1); b.inputs['Metallic'].default_value=q.get('metallic',0); st=q.get('set')
    if st:
        fd=st if os.path.isabs(st) else HERE+'/'+st; uv=N('ShaderNodeUVMap'); mp=N('ShaderNodeMapping'); ru,rv=q['repeat_m']; mp.inputs['Scale'].default_value=(1/ru,1/rv,1); K(uv.outputs[0],mp.inputs[0])
        def im(s,cs): x=N('ShaderNodeTexImage'); x.image=bpy.data.images.load(fd+'_'+s+'.png',check_existing=True); x.image.colorspace_settings.name=cs; K(mp.outputs[0],x.inputs[0]); return x
        if os.path.exists(fd+'_Colour.png'):
            c=im('Colour','sRGB'); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; K(c.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*tint,1); K(mx.outputs[2],b.inputs['Base Color'])
            if q.get('masked'): K(c.outputs[1],b.inputs['Alpha'])
        nr=im('NormalDX','Non-Color'); sp=N('ShaderNodeSeparateColor'); K(nr.outputs[0],sp.inputs[0]); iv=N('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; K(sp.outputs[1],iv.inputs[1]); cm=N('ShaderNodeCombineColor'); K(sp.outputs[0],cm.inputs[0]); K(iv.outputs[0],cm.inputs[1]); K(sp.outputs[2],cm.inputs[2]); nm=N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=q.get('normal',1.); K(cm.outputs[0],nm.inputs['Color']); K(nm.outputs[0],b.inputs['Normal'])
    if q.get('rough_map'): sr=im('Surface','Non-Color'); s2=N('ShaderNodeSeparateColor'); K(sr.outputs[0],s2.inputs[0]); K(s2.outputs[1],b.inputs['Roughness'])
    if q.get('sheen'): b.inputs['Sheen Weight'].default_value=q['sheen']; b.inputs['Sheen Roughness'].default_value=.5
sk=bpy.data.materials.new('sk'); plain(sk,(.50,.30,.22),.55); hid=bpy.data.materials.get('hid')
for n in('Body','FaceHead'):
    for s in O[n].material_slots:
        if not(s.material and s.material.name=='hid'): s.material=sk
if hid:
    me=hd.data; ix=[i for i,m in enumerate(me.materials) if m and m.name=='hid']; import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in ix],context='FACES'); bm.to_mesh(me); bm.free()
hd.hide_render=hd.hide_viewport=False; O['Body'].hide_render=O['Body'].hide_viewport=False
fl=bpy.data.meshes.new('fl'); z0=-.027; fl.from_pydata([(-3,-3,z0),(3,-3,z0),(3,3,z0),(-3,3,z0)],[],[(0,1,2,3)]); fo=O.new('fl',fl); S.collection.objects.link(fo); fm=bpy.data.materials.new('fl'); plain(fm,(.42,.42,.43),.9); fl.materials.append(fm)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.43,.45,1)
S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=24; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
try: S.eevee.use_raytracing=True; S.eevee.use_shadows=True
except Exception as e: print(e)
def L(p,e,z,c): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=z; o=O.new('l',l); S.collection.objects.link(o); o.location=c+Vector(p); o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler(); return o
#        angle target distance height lens w h
VW={'pk':(12,(.10,-.10,1.27),.62,.05,70,860,760),'bk':(4,(.05,-.12,1.0),.55,.1,70,860,600),'us':(75,(.12,0,1.22),1.0,.0,70,760,860),'us-':(-75,(-.12,0,1.22),1.0,.0,70,760,860),'cu':(50,(.27,0,1.10),.6,.15,70,760,760),'cu-':(-50,(-.27,0,1.10),.6,.15,70,760,760),'sb1':(150,(.2,0,1.32),.9,.1,70,760,760),'sb2':(-150,(-.2,0,1.32),.9,.1,70,760,760),'0':(0,(0,0,.88),4.6,.10,70,560,1000),'40':(40,(0,0,.88),4.6,.10,70,560,1000),'90':(90,(0,0,.88),4.6,.10,70,560,1000),'180':(180,(0,0,.88),4.6,.10,70,560,1000),'220':(220,(0,0,.88),4.6,.10,70,560,1000),
 'B':(8,(.014,-.14,.99),.30,.05,70,1100,760),'BL':(-35,(-.0,-.14,.99),.30,.10,70,1100,760),'BR':(45,(.05,-.13,.99),.34,.12,70,1100,760),'BT':(5,(.01,-.14,.99),.30,.45,70,1100,760),'w':(0,(0,-.05,1.0),1.25,.15,70,900,700),'w40':(40,(0,-.05,1.0),1.25,.2,70,900,700),'w90':(90,(0,0,1.0),1.3,.2,70,900,700),'w180':(180,(0,0,1.0),1.3,.2,70,900,700),'t0':(0,(0,0,1.26),2.3,.05,70,800,860),'t40':(40,(0,0,1.26),2.3,.05,70,800,860),'t90':(90,(0,0,1.26),2.3,.05,70,800,860),'t180':(180,(0,0,1.26),2.3,.05,70,800,860),'t-40':(-40,(0,0,1.26),2.3,.05,70,800,860),
 'n':(0,(0,-.03,1.53),1.0,.10,70,860,760),'n40':(42,(0,-.03,1.53),1.0,.12,70,860,760),'nb':(180,(0,.03,1.55),1.0,.25,70,860,760),'n90':(90,(0,0,1.54),1.0,.12,70,860,760),
 'si':(-38,(.10,-.03,.06),.6,.55,70,860,660),'sj':(-70,(.10,0,.06),.17,.9,24,860,660),'s':(18,(0,-.09,.07),1.35,.42,70,860,660),'sc':(30,(.12,-.05,.08),.5,.8,70,860,660),'sf':(10,(.12,-.18,.04),.5,.5,70,860,660),'s90':(100,(.10,-.08,.06),1.0,.16,70,860,660),'sb':(160,(0,-.03,.08),1.3,.3,70,860,660),'sl':(35,(.12,-.10,.05),.75,.62,70,860,660),'st':(20,(.12,-.10,.05),.75,1.6,70,860,660),
 'i':(195,(.20,0,1.15),1.1,.10,70,760,860),'i-':(165,(-.20,0,1.15),1.1,.10,70,760,860),'i2':(-60,(.22,0,1.12),1.2,.3,70,760,860),
 'h':(20,(0,-.05,.93),1.2,.05,70,800,700),'e':(35,(.26,0,1.14),.95,.10,70,760,760),'eb':(120,(.26,0,1.14),.95,.10,70,760,760),'l0':(0,(0,0,.45),2.5,.05,70,640,900),'l40':(40,(0,0,.45),2.5,.05,70,640,900),'l90':(90,(0,0,.45),2.5,.05,70,640,900),'l180':(180,(0,0,.45),2.5,.05,70,640,900)}
if 'mask' in A: # hide the skin as Unreal does: a corner of a face in the black area of the mask
    import bmesh; w_=os.path.basename(A[0]).split('.')[0].lower()
    for n,f in(('Body','body'),('FaceHead','face')):
        im=bpy.data.images.load(f'{HERE}/{w_}_{f}.png'); q=np.array(im.pixels[:]).reshape(im.size[1],im.size[0],4)[...,0]; me=O[n].data; uv=me.uv_layers[0].data; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); lu=bm.loops.layers.uv[0]
        def dark(f): c=sum((l[lu].uv for l in f.loops),Vector((0,0)))/len(f.loops); return q[min(int(c.y%1.0001*q.shape[0]),q.shape[0]-1),min(int(c.x%1.0001*q.shape[1]),q.shape[1]-1)]<.5
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if dark(f)],context='FACES'); bm.to_mesh(me); bm.free()
if os.environ.get('NOFOOT'): # Unreal hides the feet and the legs below clothes
    import bmesh; me=O['Body'].data; bm=bmesh.new(); bm.from_mesh(me); mw=O['Body'].matrix_world; bmesh.ops.delete(bm,geom=[f for f in bm.faces if (mw@f.calc_center_median()).z<float(os.environ['NOFOOT'])],context='FACES'); bm.to_mesh(me); bm.free()
for v in views:
    a,t,d,up,ln,wx,wy=VW[v]; t=Vector((t[0]*k,t[1]*k,t[2]*k)); ls=[]
    r=math.radians(a); rot=Matrix.Rotation(r,3,'Z')
    small=v[0] in 'sn'; f=.45 if small else 1
    for p,e,z in(((-1.7,-2.0,1.6),150,.7),((2.2,-1.6,.6),32,1.6),((1.0,2.2,1.6),120,.8)): ls.append(L(rot@(Vector(p)*f),e*f*f,z*f,t))
    cd=bpy.data.cameras.new('c'); cd.lens=ln; co=O.new('c',cd); S.collection.objects.link(co); q=Vector((math.sin(r),-math.cos(r),up)).normalized()*d*k; co.location=t+q; co.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.resolution_x=wx; S.render.resolution_y=wy; S.render.filepath=f'{out}_{v}.png'; bpy.ops.render.render(write_still=True)
    for l in ls: O.remove(l)
