"""Import the skinned garments (round 3c/3d) under /Game/_Local/Garments and attach them to R3 Body.

import garments_ue; garments_ue.import_all(); garments_ue.materials(); garments_ue.attach()
"""
import os
import unreal

SRC = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\export\garments"
DST = "/Game/_Local/Garments"
MESHES = ["Maria_Trousers_skinned", "Maria_Cardigan_skinned", "Maria_Blouse_skinned"]
# v3 outfit: the 3f cardigan and blouse (round 3f fit)
OUTFIT = ["Maria_Trousers_skinned", "Maria_Cardigan_skinned_3f", "Maria_Blouse_skinned_3f"]
LOG = []


def actor(label):
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    return None


def body_comp():
    r3 = actor("R3")
    for c in r3.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() == "Body":
            return c
    return None


SKEL = "/Game/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel"


def skeleton():
    return unreal.load_asset(SKEL)


def import_mesh(name):
    if skeleton() is None:
        raise RuntimeError("skeleton not found " + SKEL)
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property("skeleton", skeleton())
    ui.set_editor_property("import_animations", False)
    ui.set_editor_property("create_physics_asset", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    sk = ui.skeletal_mesh_import_data
    sk.set_editor_property("import_uniform_scale", 1.0)
    sk.set_editor_property("convert_scene", True)
    sk.set_editor_property("force_front_x_axis", False)
    sk.set_editor_property("import_morph_targets", False)
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", os.path.join(SRC, name + ".fbx"))
    t.set_editor_property("destination_path", DST)
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", False)
    t.set_editor_property("options", ui)
    t.set_editor_property("factory", unreal.FbxFactory())
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    LOG.append((name, list(t.get_editor_property("imported_object_paths"))))
    return t.get_editor_property("imported_object_paths")


def import_tex(fn):
    name = os.path.splitext(fn)[0]
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", os.path.join(SRC, fn))
    t.set_editor_property("destination_path", DST + "/Tex")
    t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", False)
    t.set_editor_property("factory", unreal.TextureFactory())
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = unreal.load_asset(DST + "/Tex/" + name)
    if name.endswith("_Normal"):
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("srgb", False)
    elif name.endswith("_Roughness"):
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property("srgb", False)
    return tex


STATUS = {}


def _deferred(key, fn):
    """Run fn in a one-shot Slate post-tick callback (a direct import inside the MCP handler crashes)."""
    STATUS[key] = "queued"
    holder = {}

    def tick(dt):
        unreal.unregister_slate_post_tick_callback(holder["h"])
        try:
            fn()
            STATUS[key] = "ok"
        except Exception as e:
            STATUS[key] = "error: " + repr(e)
        unreal.log("[garments_ue] " + key + " " + STATUS[key])

    holder["h"] = unreal.register_slate_post_tick_callback(tick)


def import_one(i):
    """Deferred: i 0..2 = mesh, 'tex' = all textures."""
    if i == "tex":
        _deferred("tex", lambda: [import_tex("T_Maria_%s_%s.png" % (g, k))
                                 for g in ("Trousers", "Cardigan", "Blouse")
                                 for k in ("BaseColor", "Normal", "Roughness")])
    else:
        _deferred(MESHES[i], lambda: import_mesh(MESHES[i]))


def import_all():
    for m in MESHES:
        import_mesh(m)
    for g in ("Trousers", "Cardigan", "Blouse"):
        for k in ("BaseColor", "Normal", "Roughness"):
            import_tex("T_Maria_%s_%s.png" % (g, k))
    save_all()
    print("imported", LOG)


MEL = unreal.MaterialEditingLibrary


def _param_mat(path, textured):
    """Base material M_GarmentBase: BaseColor/Normal/Roughness texture params or plain colour."""
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return unreal.load_asset(path)
    d, n = path.rsplit("/", 1)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(n, d, unreal.Material, unreal.MaterialFactoryNew())
    if textured:
        bc = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -600, -200)
        bc.set_editor_property("parameter_name", "BaseColor")
        tint = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, -400)
        tint.set_editor_property("parameter_name", "Tint")
        tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
        mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, -250)
        MEL.connect_material_expressions(bc, "RGB", mul, "A")
        MEL.connect_material_expressions(tint, "", mul, "B")
        MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
        nm = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -600, 50)
        nm.set_editor_property("parameter_name", "Normal")
        nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        MEL.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
        rg = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -600, 300)
        rg.set_editor_property("parameter_name", "Roughness")
        rg.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
        MEL.connect_material_property(rg, "R", unreal.MaterialProperty.MP_ROUGHNESS)
    else:
        c = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, -100)
        c.set_editor_property("parameter_name", "Color")
        MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
        r = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 100)
        r.set_editor_property("parameter_name", "Roughness")
        r.set_editor_property("default_value", 0.35)
        MEL.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    m.set_editor_property("two_sided", True)
    MEL.recompile_material(m)
    return m


def _mi(name, parent):
    path = DST + "/Mat/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        mi = unreal.load_asset(path)
    else:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, DST + "/Mat", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, parent)
    return mi


def materials():
    tex_m = _param_mat(DST + "/Mat/M_GarmentTex", True)
    col_m = _param_mat(DST + "/Mat/M_GarmentCol", False)
    mis = {}
    for g in ("Trousers", "Cardigan", "Blouse"):
        mi = _mi("MI_Maria_" + g, tex_m)
        for k in ("BaseColor", "Normal", "Roughness"):
            MEL.set_material_instance_texture_parameter_value(
                mi, k, unreal.load_asset("%s/Tex/T_Maria_%s_%s" % (DST, g, k)))
        mis["M_Maria_" + g] = mi
    b1 = _mi("MI_Cardigan_Button", col_m)
    MEL.set_material_instance_vector_parameter_value(b1, "Color", unreal.LinearColor(0.12, 0.07, 0.09, 1))
    b2 = _mi("MI_Blouse_Button", col_m)
    MEL.set_material_instance_vector_parameter_value(b2, "Color", unreal.LinearColor(0.80, 0.77, 0.70, 1))
    mis["M_Cardigan_Button"] = b1
    mis["M_Blouse_Button"] = b2
    for m in MESHES:
        sm = unreal.load_asset(DST + "/" + m)
        mats = sm.get_editor_property("materials")
        out = []
        for s in mats:
            nm = str(s.get_editor_property("material_slot_name"))
            if nm in mis:
                s.set_editor_property("material_interface", mis[nm])
            else:
                print("no MI for slot", m, nm)
            out.append(s)
        sm.set_editor_property("materials", out)
    save_all()
    print("materials done")


def attach(meshes=None):
    """One transient SkeletalMeshActor per garment (G_<name>), at the Body transform, leader pose =
    AnimDriver (leader pose does not chain; Body follows the driver too). Python cannot add instance
    components to the MetaHuman actor, so separate actors are used. Do not save the level."""
    meshes = OUTFIT if meshes is None else meshes
    body = body_comp()
    drv = actor("AnimDriver")
    lead = drv.skeletal_mesh_component if drv else body
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    out = []
    for m in meshes:
        label = "G_" + m.split("_")[1]
        a = actor(label)
        if a is None:
            a = sub.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0))
            a.set_actor_label(label)
        c = a.skeletal_mesh_component
        c.set_world_transform(body.get_world_transform(), False, False)
        c.set_skeletal_mesh_asset(unreal.load_asset(DST + "/" + m))
        c.set_leader_pose_component(lead, True)
        c.set_visibility(True)
        out.append(label)
    print("attached", out)
    return out


def save_all():
    for p in unreal.EditorAssetLibrary.list_assets(DST, recursive=True):
        unreal.EditorAssetLibrary.save_asset(p.split(".")[0], only_if_is_dirty=False)
