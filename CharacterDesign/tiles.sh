#!/bin/zsh
# tiles.sh NAME TYPE DIR [rounds] : write one skin image (NORMAL, BASECOLOR) at full detail, in 4 enlarged tiles (virtual textures load the detail step by step).
cd /path/to/CharacterDesign; mkdir -p $3
for r in $(seq ${4:-6}); do ./ue.sh "import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); R=unreal.RenderingLibrary
for c in ('r.VT.PoolSizeScale 4','r.VT.MaxUploadsPerFrame 512','r.VT.MaxPagesProducedPerFrame 512'): unreal.SystemLibrary.execute_console_command(w,c)
c=unreal.load_asset('/Game/MetaHumans/Src/$1'); v=[t for k,t in c.synthesized_face_textures.items() if str(k).split('.')[-1].split(':')[0]=='$2'][0]
f=unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB if v.get_editor_property('srgb') else unreal.TextureRenderTargetFormat.RTF_RGBA8
for i in range(4):
    rt=R.create_render_target2d(w,2048,2048,f); cv,size,ctx=R.begin_draw_canvas_to_render_target(w,rt)
    cv.draw_texture(v,unreal.Vector2D(0,0),unreal.Vector2D(2048,2048),unreal.Vector2D(.5*(i%2),.5*(i//2)),unreal.Vector2D(.5,.5),unreal.LinearColor(1,1,1,1),unreal.BlendMode.BLEND_OPAQUE)
    R.end_draw_canvas_to_render_target(w,ctx); R.export_render_target(w,rt,'$3','$2_%d.png'%i)" | grep -iE "error|exception"; sleep 1.5; stat -f %z $3/$2_*.png | tr '\n' ' '; echo; done
