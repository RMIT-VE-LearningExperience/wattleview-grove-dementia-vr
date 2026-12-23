"""wear.py: materials() makes the garment materials; wear('Maria82_A5') puts the clothes on the character in the studio (they follow its Body); undress() removes them."""
import unreal,studio
D='/Game/Stage1/Garments'; EA=unreal.EditorAssetLibrary; ME=unreal.MaterialEditingLibrary; AT=unreal.AssetToolsHelpers.get_asset_tools()
V='_v6'; AS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L=unreal.LinearColor
def parent():
    p=D+'/M_Fabric'
    if EA.does_asset_exist(p): EA.delete_asset(p)
    m=AT.create_asset('M_Fabric',D,unreal.Material,unreal.MaterialFactoryNew()); E=lambda c,x,y: ME.create_material_expression(m,c,x,y); K=ME.connect_material_expressions; P=ME.connect_material_property; MP=unreal.MaterialProperty
    m.set_editor_property('two_sided',True); m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_CLOTH); m.set_editor_property('used_with_skeletal_mesh',True); m.set_editor_property('use_material_attributes',True); MA=E(unreal.MaterialExpressionMakeMaterialAttributes,-150,0); P(MA,'',MP.MP_MATERIAL_ATTRIBUTES)
    def sc(n,v,x,y): e=E(unreal.MaterialExpressionScalarParameter,x,y); e.set_editor_property('parameter_name',n); e.set_editor_property('default_value',v); return e
    def vc(n,v,x,y): e=E(unreal.MaterialExpressionVectorParameter,x,y); e.set_editor_property('parameter_name',n); e.set_editor_property('default_value',L(*v)); return e
    def mul(a,ao,b,bo,x,y): e=E(unreal.MaterialExpressionMultiply,x,y); K(a,ao,e,'A'); K(b,bo,e,'B'); return e
    uv=E(unreal.MaterialExpressionTextureCoordinate,-1500,0); u,v=sc('RepeatU',12.5,-1500,120),sc('RepeatV',15.6,-1500,220); ap=E(unreal.MaterialExpressionAppendVector,-1300,150); K(u,'',ap,'A'); K(v,'',ap,'B'); t=mul(uv,'',ap,'',-1130,60)
    def tex(n,f,y,ty):
        e=E(unreal.MaterialExpressionTextureSampleParameter2D,-900,y); e.set_editor_property('parameter_name',n); e.set_editor_property('texture',unreal.load_asset(D+'/Textures/T_Rose_'+f)); e.set_editor_property('sampler_type',ty); K(t,'',e,'UVs'); return e
    S=unreal.MaterialSamplerType; c=tex('Colour','Colour',-300,S.SAMPLERTYPE_COLOR); n=tex('Normal','NormalDX',0,S.SAMPLERTYPE_NORMAL); s=tex('Surface','Surface',300,S.SAMPLERTYPE_MASKS)
    tint=vc('Tint',(1,1,1,1),-900,-520); cc=mul(c,'RGB',tint,'',-600,-300); K(cc,'',MA,'BaseColor')
    fl=E(unreal.MaterialExpressionFlattenNormal,-600,0) if False else None
    st=sc('NormalStrength',1.0,-900,200); one=E(unreal.MaterialExpressionConstant3Vector,-750,150); one.set_editor_property('constant',L(0,0,1)); lp=E(unreal.MaterialExpressionLinearInterpolate,-560,60); K(one,'',lp,'A'); K(n,'RGB',lp,'B'); K(st,'',lp,'Alpha'); K(lp,'',MA,'Normal')
    K(s,'G',MA,'Roughness'); K(s,'R',MA,'AmbientOcclusion')
    fz=vc('Fuzz',(1,1,1,1),-600,500); ff=mul(cc,'',fz,'',-400,460); K(ff,'',MA,'SubsurfaceColor'); print('CLOTH',K(sc('Cloth',.45,-400,620),'',MA,'ClearCoat')); print('SPEC',K(sc('Specular',.25,-400,720),'',MA,'Specular'))
    ME.recompile_material(m); EA.save_loaded_asset(m); return m
def plain():
    p=D+'/M_Button'
    if EA.does_asset_exist(p): EA.delete_asset(p)
    m=AT.create_asset('M_Button',D,unreal.Material,unreal.MaterialFactoryNew()); m.set_editor_property('used_with_skeletal_mesh',True)
    for n,pr,v in(('Tint',unreal.MaterialProperty.MP_BASE_COLOR,(.2,.05,.06,1)),('Rough',unreal.MaterialProperty.MP_ROUGHNESS,.35)):
        e=ME.create_material_expression(m,unreal.MaterialExpressionVectorParameter if n=='Tint' else unreal.MaterialExpressionScalarParameter,-300,0 if n=='Tint' else 200); e.set_editor_property('parameter_name',n); e.set_editor_property('default_value',L(*v) if n=='Tint' else v); ME.connect_material_property(e,'',pr)
    ME.recompile_material(m); EA.save_loaded_asset(m); return m
def detail():
    """M_Detail: leather and stitches: normal shading, texture maps, opacity from the alpha of the colour map when Masked = 1"""
    p=D+'/M_Detail'
    if EA.does_asset_exist(p): return unreal.load_asset(p)
    m=AT.create_asset('M_Detail',D,unreal.Material,unreal.MaterialFactoryNew()); E=lambda c,x,y: ME.create_material_expression(m,c,x,y); K=ME.connect_material_expressions; P=ME.connect_material_property; MP=unreal.MaterialProperty; S=unreal.MaterialSamplerType
    m.set_editor_property('used_with_skeletal_mesh',True); m.set_editor_property('two_sided',True); m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED)
    def sc(n,v,x,y): e=E(unreal.MaterialExpressionScalarParameter,x,y); e.set_editor_property('parameter_name',n); e.set_editor_property('default_value',v); return e
    uv=E(unreal.MaterialExpressionTextureCoordinate,-1500,0); ap=E(unreal.MaterialExpressionAppendVector,-1300,150); K(sc('RepeatU',25,-1500,120),'',ap,'A'); K(sc('RepeatV',25,-1500,220),'',ap,'B'); t=E(unreal.MaterialExpressionMultiply,-1130,60); K(uv,'',t,'A'); K(ap,'',t,'B')
    def tex(n,f,y,ty): e=E(unreal.MaterialExpressionTextureSampleParameter2D,-900,y); e.set_editor_property('parameter_name',n); e.set_editor_property('texture',unreal.load_asset(D+'/Textures/T_MLeather_'+f)); e.set_editor_property('sampler_type',ty); K(t,'',e,'UVs'); return e
    c=tex('Colour','Colour',-300,S.SAMPLERTYPE_COLOR); n=tex('Normal','NormalDX',0,S.SAMPLERTYPE_NORMAL); s=tex('Surface','Surface',300,S.SAMPLERTYPE_MASKS)
    ti=E(unreal.MaterialExpressionVectorParameter,-900,-520); ti.set_editor_property('parameter_name','Tint'); ti.set_editor_property('default_value',L(1,1,1,1)); cc=E(unreal.MaterialExpressionMultiply,-600,-300); K(c,'RGB',cc,'A'); K(ti,'',cc,'B'); P(cc,'',MP.MP_BASE_COLOR)
    one=E(unreal.MaterialExpressionConstant3Vector,-750,150); one.set_editor_property('constant',L(0,0,1)); lp=E(unreal.MaterialExpressionLinearInterpolate,-560,60); K(one,'',lp,'A'); K(n,'RGB',lp,'B'); K(sc('NormalStrength',1.,-900,200),'',lp,'Alpha'); P(lp,'',MP.MP_NORMAL)
    P(sc('Rough',.4,-560,250),'',MP.MP_ROUGHNESS); P(s,'R',MP.MP_AMBIENT_OCCLUSION)
    o1=E(unreal.MaterialExpressionConstant,-560,420); o1.set_editor_property('r',1.); lo=E(unreal.MaterialExpressionLinearInterpolate,-380,420); K(o1,'',lo,'A'); K(c,'A',lo,'B'); K(sc('Masked',0.,-560,520),'',lo,'Alpha'); P(lo,'',MP.MP_OPACITY_MASK)
    ME.recompile_material(m); EA.save_loaded_asset(m); return m
def detail2():
    """M_Detail2: as M_Detail, but the roughness comes from Surface.G x Rough and the atlas has an offset in V (the import turns V in units of 1 m). For the shoes: leather and stitches: normal shading, texture maps, opacity from the alpha of the colour map when Masked = 1"""
    p=D+'/M_Detail2'
    if EA.does_asset_exist(p): return unreal.load_asset(p)
    m=AT.create_asset('M_Detail2',D,unreal.Material,unreal.MaterialFactoryNew()); E=lambda c,x,y: ME.create_material_expression(m,c,x,y); K=ME.connect_material_expressions; P=ME.connect_material_property; MP=unreal.MaterialProperty; S=unreal.MaterialSamplerType
    m.set_editor_property('used_with_skeletal_mesh',True); m.set_editor_property('two_sided',True); m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED)
    def sc(n,v,x,y): e=E(unreal.MaterialExpressionScalarParameter,x,y); e.set_editor_property('parameter_name',n); e.set_editor_property('default_value',v); return e
    uv=E(unreal.MaterialExpressionTextureCoordinate,-1500,0); ap=E(unreal.MaterialExpressionAppendVector,-1300,150); K(sc('RepeatU',25,-1500,120),'',ap,'A'); K(sc('RepeatV',25,-1500,220),'',ap,'B'); t=E(unreal.MaterialExpressionMultiply,-1130,60); K(uv,'',t,'A'); K(ap,'',t,'B')
    ov=E(unreal.MaterialExpressionAppendVector,-1130,260); K(sc('OffsetU',0.,-1300,300),'',ov,'A'); K(sc('OffsetV',0.,-1300,400),'',ov,'B'); of=E(unreal.MaterialExpressionAdd,-1010,100); K(t,'',of,'A'); K(ov,'',of,'B')
    def tex(n,f,y,ty): e=E(unreal.MaterialExpressionTextureSampleParameter2D,-900,y); e.set_editor_property('parameter_name',n); e.set_editor_property('texture',unreal.load_asset(D+'/Textures/T_MLeather_'+f)); e.set_editor_property('sampler_type',ty); K(of,'',e,'UVs'); return e
    c=tex('Colour','Colour',-300,S.SAMPLERTYPE_COLOR); n=tex('Normal','NormalDX',0,S.SAMPLERTYPE_NORMAL); s=tex('Surface','Surface',300,S.SAMPLERTYPE_MASKS)
    ti=E(unreal.MaterialExpressionVectorParameter,-900,-520); ti.set_editor_property('parameter_name','Tint'); ti.set_editor_property('default_value',L(1,1,1,1)); cc=E(unreal.MaterialExpressionMultiply,-600,-300); K(c,'RGB',cc,'A'); K(ti,'',cc,'B'); P(cc,'',MP.MP_BASE_COLOR)
    one=E(unreal.MaterialExpressionConstant3Vector,-750,150); one.set_editor_property('constant',L(0,0,1)); lp=E(unreal.MaterialExpressionLinearInterpolate,-560,60); K(one,'',lp,'A'); K(n,'RGB',lp,'B'); K(sc('NormalStrength',1.,-900,200),'',lp,'Alpha'); P(lp,'',MP.MP_NORMAL)
    ro=E(unreal.MaterialExpressionMultiply,-380,250); K(s,'G',ro,'A'); K(sc('Rough',1.,-560,250),'',ro,'B'); P(ro,'',MP.MP_ROUGHNESS); P(s,'R',MP.MP_AMBIENT_OCCLUSION)
    o1=E(unreal.MaterialExpressionConstant,-560,420); o1.set_editor_property('r',1.); lo=E(unreal.MaterialExpressionLinearInterpolate,-380,420); K(o1,'',lo,'A'); K(c,'A',lo,'B'); K(sc('Masked',0.,-560,520),'',lo,'Alpha'); P(lo,'',MP.MP_OPACITY_MASK)
    ME.recompile_material(m); EA.save_loaded_asset(m); return m
def mi(name,par,tex=None,rep=None,sc={},vec={}):
    p=D+'/'+name; m=unreal.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(name,D,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(m,par)
    if tex:
        for k,f in(('Colour','Colour'),('Normal','NormalDX'),('Surface','Surface')): ME.set_material_instance_texture_parameter_value(m,k,unreal.load_asset(D+'/Textures/T_%s_%s'%(tex,f)))
        ME.set_material_instance_scalar_parameter_value(m,'RepeatU',1/rep[0]); ME.set_material_instance_scalar_parameter_value(m,'RepeatV',1/rep[1])
    for k,v in sc.items(): ME.set_material_instance_scalar_parameter_value(m,k,v)
    for k,v in vec.items(): ME.set_material_instance_vector_parameter_value(m,k,L(*v))
    ME.update_material_instance(m); EA.save_loaded_asset(m); return m
def materials(rebuild=False):
    F=parent() if rebuild or not EA.does_asset_exist(D+'/M_Fabric') else unreal.load_asset(D+'/M_Fabric'); B=plain() if rebuild or not EA.does_asset_exist(D+'/M_Button') else unreal.load_asset(D+'/M_Button')
    R={'M_cardigan':mi('MI_Cardigan',F,'Rose',(.080,.064)),'M_rib':mi('MI_Rib',F,'Rib',(.066,.0594)),'M_btn_c':mi('MI_ButtonRose',B,vec={'Tint':(.17,.045,.055,1)}),'M_btn_hole':mi('MI_ButtonHole',B,vec={'Tint':(.03,.01,.012,1)},sc={'Rough':.8}),
       'M_blouse':mi('MI_Blouse',F,'Ivory',(.039,.039)),'M_collar':mi('MI_Collar',F,'Ivory',(.039,.039)),'M_btn_b':mi('MI_ButtonIvory',B,vec={'Tint':(.72,.70,.64,1)},sc={'Rough':.25}),
       'M_trousers':mi('MI_Trousers',F,'Charcoal',(.061,.061)),'M_waistband':mi('MI_Waistband',F,'Charcoal',(.061,.061))}
    for g in('Cardigan','Blouse','Trousers'):
        k=unreal.load_asset(D+'/SK_Maria_'+g+V); ms=list(k.get_editor_property('materials')); out=[]
        for q in ms:
            n=str(q.get_editor_property('material_slot_name')); q.set_editor_property('material_interface',R.get(n)); out.append(q); print(g,n,R.get(n) is not None)
        k.set_editor_property('materials',out); EA.save_loaded_asset(k)
def metal():
    """M_Metal: brushed steel for the buckle and the badge clip (made once)"""
    p=D+'/M_Metal'
    if EA.does_asset_exist(p): return unreal.load_asset(p)
    ml=unreal.MaterialEditingLibrary; m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Metal',D,unreal.Material,unreal.MaterialFactoryNew()); m.set_editor_property('used_with_skeletal_mesh',True); P=unreal.MaterialProperty
    t=ml.create_material_expression(m,unreal.MaterialExpressionVectorParameter,-400,0); t.set_editor_property('parameter_name','Tint'); t.set_editor_property('default_value',unreal.LinearColor(.5,.5,.5,1)); ml.connect_material_property(t,'',P.MP_BASE_COLOR)
    r=ml.create_material_expression(m,unreal.MaterialExpressionScalarParameter,-400,200); r.set_editor_property('parameter_name','Rough'); r.set_editor_property('default_value',.3); ml.connect_material_property(r,'',P.MP_ROUGHNESS)
    k=ml.create_material_expression(m,unreal.MaterialExpressionConstant,-400,300); k.set_editor_property('r',1.0); ml.connect_material_property(k,'',P.MP_METALLIC); ml.recompile_material(m); EA.save_loaded_asset(m); return m
def dress_set(st,spec):
    """spec: {slot: (kind, texture set or None, (repeat U,V) or None, tint, roughness)} ; kind 'fabric' or 'plain'. Puts the materials on SK_<st>_*"""
    F=unreal.load_asset(D+'/M_Fabric'); B=unreal.load_asset(D+'/M_Button'); R={}
    for s,(k,t,rep,tint,ro) in spec.items():
        n='MI_%s_%s'%(st,s.replace('M_','')); R[s]=mi(n,detail2(),t,rep,vec={'Tint':(*tint,1)},sc={'Rough':ro,'Masked':0.,'NormalStrength':1.,'OffsetV':1-1/rep[1]}) if k=='atlas' else mi(n,detail(),t,rep,vec={'Tint':(*tint,1)},sc={'Rough':ro,'Masked':float(k=='masked'),'NormalStrength':.55}) if k in('leather','masked') else mi(n,F,t,rep,vec={'Tint':(*tint,1)},sc=ro if isinstance(ro,dict) else {}) if k=='fabric' else mi(n,metal() if s=='M_badge_clip' or k=='metal' else B,vec={'Tint':(*tint,1)},sc={'Rough':ro})
    for p in EA.list_assets(D,False):
        if ('/SK_%s_'%st) in p:
            k=unreal.load_asset(p.split('.')[0]); ms=list(k.get_editor_property('materials')); out=[]
            for q in ms:
                n=str(q.get_editor_property('material_slot_name')); q.set_editor_property('material_interface',R.get(n)); out.append(q)
                if n not in R: print('NO MATERIAL',p,n)
            k.set_editor_property('materials',out); EA.save_loaded_asset(k)
def wear_set(label,st):
    undress(); c=studio.find_actor(label); b=[x for x in c.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name()=='Body'][0]
    for p in EA.list_assets(D,False):
        if ('/SK_%s_'%st) in p:
            a=AS.spawn_actor_from_class(unreal.SkeletalMeshActor,c.get_actor_location(),c.get_actor_rotation()); a.set_actor_label('G_'+p.split('_')[-1]); k=a.skeletal_mesh_component; k.set_skeletal_mesh_asset(unreal.load_asset(p.split('.')[0])); k.set_leader_pose_component(b); k.set_world_transform(b.get_world_transform(),False,False); print('ON',p.split('/')[-1])
def undress():
    for a in AS.get_all_level_actors():
        if a.get_actor_label().startswith('G_'): AS.destroy_actor(a)
def wear(label,parts=('Cardigan','Blouse','Trousers')):
    undress(); c=studio.find_actor(label); b=[x for x in c.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name()=='Body'][0]
    for g in parts:
        a=AS.spawn_actor_from_class(unreal.SkeletalMeshActor,c.get_actor_location(),c.get_actor_rotation()); a.set_actor_label('G_'+g); k=a.skeletal_mesh_component; k.set_skeletal_mesh_asset(unreal.load_asset(D+'/SK_Maria_'+g+V)); k.set_leader_pose_component(b)
        k.set_world_transform(b.get_world_transform(),False,False); bd=a.get_actor_bounds(False); print(g,bd[0],bd[1])

def skin(label,mask=None,tint=None,face=None,fmask=None,shrink=None):
    """mask: texture name in Garments/Textures that hides the body under the clothes. tint: (r,g,b) on the body skin, so that the hands match the face. Say it again after each placement."""
    c=studio.find_actor(label); m=[x for x in c.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name()=='Body'][0].get_material(0)
    if mask: m.set_texture_parameter_value('HideMaskTexture',unreal.load_asset(D+'/Textures/'+mask))
    if tint: m.set_vector_parameter_value('Basecolor Global Multiply',L(*tint,1))
    if face or fmask or shrink:
        f=[x for x in c.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name()=='Face'][0]
        for i,n in enumerate(f.get_material_slot_names()):
            q=f.get_material(i)
            if 'head' in str(n) and isinstance(q,unreal.MaterialInstanceDynamic):
                if face: q.set_vector_parameter_value('Basecolor Global Multiply',L(*face,1))
                if fmask: q.set_texture_parameter_value('HideMaskTexture',q.get_editor_property('parent').get_texture_parameter_value('HideMaskTexture') if fmask=='NONE' and hasattr(q.get_editor_property('parent'),'get_texture_parameter_value') else unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(q.get_editor_property('parent'),'HideMaskTexture') if fmask=='NONE' else unreal.load_asset(D+'/Textures/'+fmask))
                if shrink is not None: q.set_scalar_parameter_value('HideMaskMaxShrinkDistance',shrink)   # cm; for the grey part of the masks of covmask.py
    print('SKIN',m.get_texture_parameter_value('HideMaskTexture').get_name(),m.get_vector_parameter_value('Basecolor Global Multiply'))
