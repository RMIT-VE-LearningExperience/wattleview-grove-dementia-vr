"""prop.py (Unreal): clipboard as an own object. make(): import mesh + materials (/Game/Stage1/Props); place(label,take): actor Prop_Clipboard; at(take,t): puts it on its own path (data/board_<take>.json)."""
import unreal,json,studio
R='/path/to/CharacterDesign/'; D='/Game/Stage1/Props'; EA=unreal.EditorAssetLibrary; _p={}
def _imp(f,n,opt=None):
    [unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.%s 0'%k) for k in('PNG','FBX')]   # Interchange waits inside the connector task and stops the editor
    t=unreal.AssetImportTask(); t.set_editor_property('factory',unreal.TextureFactory() if f.endswith('png') else unreal.FbxFactory()); [t.set_editor_property(k,v) for k,v in dict(filename=f,destination_path=D,destination_name=n,replace_existing=True,automated=True,save=True).items()]
    if opt: t.set_editor_property('options',opt)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); return unreal.load_asset(D+'/'+n)
def _mat(n,tex=None,col=None,rough=.6,metal=0.,spec=.5):
    p=D+'/'+n
    if EA.does_asset_exist(p): EA.delete_asset(p)
    L=unreal.MaterialEditingLibrary; m=unreal.AssetToolsHelpers.get_asset_tools().create_asset(n,D,unreal.Material,unreal.MaterialFactoryNew()); P=unreal.MaterialProperty
    if tex: x=L.create_material_expression(m,unreal.MaterialExpressionTextureSample,-400,0); x.set_editor_property('texture',tex); L.connect_material_property(x,'RGB',P.MP_BASE_COLOR)
    else: x=L.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-400,0); x.set_editor_property('constant',unreal.LinearColor(*col,1)); L.connect_material_property(x,'',P.MP_BASE_COLOR)
    for v,q,y in((rough,P.MP_ROUGHNESS,200),(metal,P.MP_METALLIC,300),(spec,P.MP_SPECULAR,400)): c=L.create_material_expression(m,unreal.MaterialExpressionConstant,-400,y); c.set_editor_property('r',v); L.connect_material_property(c,'',q)
    L.recompile_material(m); EA.save_loaded_asset(m); return m
def make():
    S=R+'Saved/star15/prop/'; pg=_imp(S+'T_Page.png','T_Page'); bd=_imp(S+'T_Board.png','T_Board'); o=unreal.FbxImportUI(); o.set_editor_property('import_materials',False); o.set_editor_property('import_textures',False); o.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH); o.set_editor_property('import_as_skeletal',False)
    m=_imp(S+'SM_Clipboard.fbx','SM_Clipboard',o); M=dict(board=_mat('M_ClipBoard',bd,rough=.55),paper=_mat('M_Page',pg,rough=.75,spec=.3),paperblank=_mat('M_PageBlank',col=(.86,.85,.81),rough=.75,spec=.3),metal=_mat('M_ClipMetal',col=(.62,.62,.63),rough=.24,metal=1.))
    for i,s in enumerate(m.get_editor_property('static_materials')): n=str(s.material_slot_name); m.set_material(i,M[n]); print('slot',i,n)
    EA.save_loaded_asset(m); b=m.get_bounding_box(); print('CLIPBOARD',b.min,b.max)
def place():
    E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); [E.destroy_actor(a) for a in E.get_all_level_actors() if a.get_actor_label().startswith('Prop_')]
    a=E.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,0)); a.set_actor_label('Prop_Clipboard'); c=a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(unreal.load_asset(D+'/SM_Clipboard')); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); return a
def at(label,take,t):
    """the board at time t of the take, in the space of the placed person"""
    if take not in _p: _p[take]=json.load(open(R+'motion/data/board_%s.json'%take))
    J=_p[take]; x=min(max(t*J['fps'],0),len(J['C'])-1.001); i=int(x); u=x-i; C,Q=J['C'],J['Q']; c=[a+(b-a)*u for a,b in zip(C[i],C[i+1])]; q=[a+(b-a)*u for a,b in zip(Q[i],Q[i+1])]; n=sum(v*v for v in q)**.5; q=unreal.Quat(*[v/n for v in q]); T=studio.find_actor(label).get_actor_transform(); w=unreal.Transform(); w.translation=unreal.Vector(*c); w.rotation=q*unreal.Quat(0,0,1,0); w.scale3d=unreal.Vector(1,1,1)
    (studio.find_actor('Prop_Clipboard') or place()).set_actor_transform(unreal.MathLibrary.compose_transforms(w,T),False,False)
