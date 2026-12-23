"""imp.py (Unreal): garden plants (garden/fbx), textures and materials -> /Game/Stage1/Garden. Runs one step for each editor tick; log /tmp/wg_garden.log."""
import unreal,glob,os,traceback
R='/path/to/CharacterDesign/garden/'; D='/Game/Stage1/Garden'; EA=unreal.EditorAssetLibrary; L=unreal.MaterialEditingLibrary; P=unreal.MaterialProperty; LOG='/tmp/wg_garden.log'
def log(*a): open(LOG,'a').write(' '.join(str(x) for x in a)+'\n')
def task(f,n,fac,opt=None):
    t=unreal.AssetImportTask(); [t.set_editor_property(k,v) for k,v in dict(filename=f,destination_path=D,destination_name=n,replace_existing=True,automated=True,save=True,factory=fac).items()]
    if opt: t.set_editor_property('options',opt)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); return unreal.load_asset(D+'/'+n)
def tex(n):
    x=task(R+'tex/%s.png'%n,'T_G_'+n,unreal.TextureFactory()); nm=n.endswith('_N')
    if nm: x.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
    x.set_editor_property('srgb',not nm); EA.save_loaded_asset(x); log('tex',n)
def mat(n,t=None,col=None,rough=.6,foliage=None,normal=None,tile=1.,tint=None,spec=.4):
    p=D+'/M_'+n
    if EA.does_asset_exist(p): EA.delete_asset(p)
    m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_'+n,D,unreal.Material,unreal.MaterialFactoryNew()); N=lambda c,x,y:L.create_material_expression(m,c,x,y); C=L.connect_material_expressions
    def k3(v,y): q=N(unreal.MaterialExpressionConstant3Vector,-700,y); q.set_editor_property('constant',unreal.LinearColor(*v,1)); return q
    def mul(a,ao,b,bo,x,y): q=N(unreal.MaterialExpressionMultiply,x,y); C(a,ao,q,'A'); C(b,bo,q,'B'); return q
    uv=None
    if tile!=1: uv=N(unreal.MaterialExpressionTextureCoordinate,-1100,0); uv.set_editor_property('u_tiling',tile); uv.set_editor_property('v_tiling',tile)
    if t:
        x=N(unreal.MaterialExpressionTextureSample,-900,0); x.set_editor_property('texture',unreal.load_asset(D+'/T_G_'+t)); o='RGB'
        if uv: C(uv,'',x,'UVs')
        if tint: x=mul(x,'RGB',k3(tint,150),'',-450,0); o=''
    else: x=k3(col,0); o=''
    # each plant part is a little lighter or darker than the next one
    ob=N(unreal.MaterialExpressionPerInstanceRandom,-700,-200) if False else None
    L.connect_material_property(x,o,P.MP_BASE_COLOR)
    for v,q,y in((rough,P.MP_ROUGHNESS,300),(spec,P.MP_SPECULAR,400)): c=N(unreal.MaterialExpressionConstant,-450,y); c.set_editor_property('r',v); L.connect_material_property(c,'',q)
    if normal: q=N(unreal.MaterialExpressionTextureSample,-900,500); q.set_editor_property('texture',unreal.load_asset(D+'/T_G_'+normal)); q.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); (C(uv,'',q,'UVs') if uv else None); L.connect_material_property(q,'RGB',P.MP_NORMAL)
    if foliage: m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.set_editor_property('two_sided',True); s=mul(x,o,k3(foliage,700),'',-300,700); L.connect_material_property(s,'',P.MP_SUBSURFACE_COLOR)
    L.recompile_material(m); EA.save_loaded_asset(m); log('mat',n)
MATS=dict(G_leaf=dict(t='leaf_C',rough=.52,foliage=(1.5,1.7,.55)),G_fig=dict(t='fig_C',rough=.55,foliage=(1.4,1.6,.5)),G_stem=dict(col=(.12,.17,.05),foliage=(.6,.8,.3)),G_bark=dict(col=(.17,.14,.11),rough=.9),G_red=dict(col=(.50,.035,.012),rough=.22),G_orange=dict(col=(.55,.17,.02),rough=.24),G_green=dict(col=(.22,.31,.06),rough=.28),G_wood=dict(t='wood_C',normal='wood_N',rough=.85),G_twine=dict(col=(.38,.28,.15),rough=.9),G_grass=dict(col=(.10,.17,.035),rough=.6,foliage=(1.3,1.6,.5)),G_figf=dict(col=(.07,.03,.06),rough=.5),G_soil=dict(t='soil_C',normal='soil_N',rough=.95,tile=3.),G_ground=dict(col=(.045,.075,.02),rough=.95),G_frame=dict(t='frame_C',normal='frame_N',rough=.55),G_fence=dict(t='wood_C',normal='wood_N',rough=.9,tint=(.95,.85,.72)),G_fenceP=dict(t='wood_C',normal='wood_N',rough=.9,tint=(3.2,2.9,2.5)),G_stakeP=dict(t='wood_C',normal='wood_N',rough=.85,tint=(2.4,2.0,1.6)))
def static(n):
    o=unreal.FbxImportUI(); [o.set_editor_property(k,v) for k,v in dict(import_materials=False,import_textures=False,mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False).items()]; o.static_mesh_import_data.set_editor_property('combine_meshes',True); o.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    m=task(R+'fbx/%s.fbx'%n,'SM_'+n,unreal.FbxFactory(),o); S=[]
    for i,s in enumerate(m.get_editor_property('static_materials')): k=str(s.material_slot_name); S.append(k); m.set_material(i,unreal.load_asset(D+'/M_'+k))
    EA.save_loaded_asset(m); b=m.get_bounding_box(); log('mesh',n,S,b.min.to_tuple(),b.max.to_tuple())
def go(only=None):
    open(LOG,'w').write(''); [unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.%s 0'%k) for k in('PNG','FBX')]
    J=[lambda n=os.path.basename(f)[:-4]:tex(n) for f in sorted(glob.glob(R+'tex/*.png'))]+[lambda n=n,k=k:mat(n,**k) for n,k in MATS.items()]+[lambda n=os.path.basename(f)[:-4]:static(n) for f in sorted(glob.glob(R+'fbx/*.fbx'))]; s=dict(i=0,b=False)
    if only=='mat': J=J[len(glob.glob(R+'tex/*.png')):-len(glob.glob(R+'fbx/*.fbx'))]
    def tick(dt):
        if s['b']: return
        s['b']=True
        if s['i']>=len(J): unreal.unregister_slate_post_tick_callback(s['h']); log('DONE'); return
        try: J[s['i']]()
        except Exception: log(traceback.format_exc())
        s['i']+=1; s['b']=False
    s['h']=unreal.register_slate_post_tick_callback(tick)

def some(mats,meshes):
    """one step for each editor tick, log at the end DONE"""
    open(LOG,'w').write(''); [unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.%s 0'%k) for k in('PNG','FBX')]
    J=[lambda n=n:mat(n,**MATS[n]) for n in mats]+[lambda n=n:static(n) for n in meshes]; s=dict(i=0,b=False)
    def tick(dt):
        if s['b']: return
        s['b']=True
        if s['i']>=len(J): unreal.unregister_slate_post_tick_callback(s['h']); log('DONE'); return
        try: J[s['i']]()
        except Exception: log(traceback.format_exc())
        s['i']+=1; s['b']=False
    s['h']=unreal.register_slate_post_tick_callback(tick)
