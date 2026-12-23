#!/bin/zsh
# texout.sh NAME DIR : write the skin images of a character as PNG, through a render target.
# Do NOT use AssetExportTask on them: they have no source data and the editor closes (2026-12-22).
cd /path/to/CharacterDesign; mkdir -p $2
./ue.sh "import unreal
c=unreal.load_asset('/Game/MetaHumans/Src/$1'); R=unreal.RenderingLibrary; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for k,v in c.get_editor_property('synthesized_face_textures').items():
    n=str(k).split('.')[-1].split(':')[0]
    if not v: print(n,None); continue
    s=v.blueprint_get_size_x(); col=v.get_editor_property('srgb')
    rt=R.create_render_target2d(w,s,s,unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB if col else unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cv,size,ctx=R.begin_draw_canvas_to_render_target(w,rt)
    cv.draw_texture(v,unreal.Vector2D(0,0),unreal.Vector2D(s,s),unreal.Vector2D(0,0),unreal.Vector2D(1,1),unreal.LinearColor(1,1,1,1),unreal.BlendMode.BLEND_OPAQUE)
    R.end_draw_canvas_to_render_target(w,ctx); R.export_render_target(w,rt,'$2',n+'.png'); print(n,s,col,v.get_editor_property('compression_settings'))"
ls -la $2
