# E20 — blouse v20 (g23 rest shape), import, proofs on v3n (step A)

Date 2026-11-24. Editor UE 5.7.4, /Temp/Untitled_1 (not saved). No commit. No crash. No refused call.

## Export (Blender 4.5.16, headless)
g23/g23_export.py: WRITE err 6e-6 cm, EXPORT DONE -> export/garments/v20b/MariaElder_Blouse_v20.fbx (1.25 MB) + v20b_work.blend.
g23/g23_fbxcheck.py vs v16 FBX: verts 9693, polys/slots/groups/uv/bones(341)/weights/scales all True.
FBXMOVE: outside island max 0.0, inside island max 1.87.

## Asset
/Game/_Local/Garments/v20b/SKM_Maria_Blouse_v20 — saved (save_asset only_if_is_dirty=False), .uasset 2.86 MB.
Deferred import e20/imp20.py (copy of e18/imp17.py, paths only), result e20/imp20_Blouse.txt = imported + done.
Skeleton metahuman_base_skel, no physics asset, 0 morphs, 1 LOD (v16: 1). Render verts LOD0 12546 = v16 12546.
Bounds extent v20 (14.61, 14.32, 16.45) vs v16 (14.61, 13.74, 16.32).
Slots M_blouse -> MI_H10_Blouse_C1, M_collar -> MI_H10_Blouse_C1, M_btn_b -> MI_H6_BlouseButton.
Note: setting material_interface on items of the got list did not stick; a new SkeletalMaterial list call failed
silently; set_editor_property('materials', v16.get_editor_property('materials')) worked (slot names checked equal first).

## Actor
e20/swap20.py (copy of e14/swap14.py), G_KINDS=('Blouse',), G_MESH14 Blouse -> v20. H4_Blouse = v20, leader AnimDriver.
Blouse v16 asset unchanged (revert: same call with G_MESH14 Blouse -> v16/SKM_Maria_Blouse_v16).

## Proofs (clips/e20_proofs/)
Clip frames 40/130/200/240/290: face_mode_v3n anim, e16_settex r13e (Texture2D_13), e20/clip20.py (= clip14e.py),
G_FRAMES list, G_RESTORE True. frames_meta cam and eye equal v5 at every frame. Raw in clipframes/, copies e20_clip_f*.png.
Sheets e20/sheets20.py: e20_cmp_f{0240,0200,0130,0040}.png; collar 2x crop (780,700,1500,1080): e20_cmp_collar_f{0240,0290}.png.
Stills (face leader, e20/stills20.py = e18.py + keys): e20_collar_{front,q3l,q3r,back}.png (f240, ortho 30, neck_01 z-3;
az 0/-45/+45/180), e20_vneck_f150.png (E18 vneck key).

## Look
- Better than v5: the large skin V below the neck is gone at f130/f200/f240/f290.
- FAIL: a narrow skin slit stays below the collar closure, above the top blouse button, with ragged edges and small
  blouse fragments (f240, f290 crops, collar_front, collar_q3r; small pink speck in collar_q3l).
- FAIL: ragged, saw-tooth inner edge of the collar stand on both sides of the neck, with white fragments and skin in the
  notches (her right in clip frames f240/f290; her left in collar_q3r).
- Collar lower edge has a dark jagged line where it meets the cardigan (collar_q3l, collar_back).
- Back: collar lies flat and low, no stand visible at the nape; smooth, no gap.
- vneck f150: no blouse through the cardigan; known underbust fold and knit-normal stripes (cardigan, not new).

## End state (verified, read-only)
LS_V3Proof @150; face leader SkeletalMeshComponent0. Capture (189.17,-24.63,145.40) yaw 172 fov 19 PERSPECTIVE,
PRM_RENDER_SCENE_PRIMITIVES, ortho 1536, FINAL_COLOR_LDR, cef/com False, aprs True. CLIP_HANDLE None.
Dirty: M_H4_Cloth, /Temp/Untitled_1. Mask ON (Texture2D_13). Cardigan v17, Trousers v16, Blouse v20, Footwear v14.

## Step B: clip v6 (blouse v20, E19 recipe)
- Scene check OK (blouse v20, cardigan v17, trousers v16, footwear v14, mask ON). Face anim mode (p16/face_mode_v3n.py,
  LS_Clip24_Blink_v3n); mask re-applied with e16_settex(pitmask_r13e.png) -> Texture2D_14.
- Render: e20/clip20.py (copy of e14/clip14e.py), frames 0-311, G_TICKS=3, G_WARM=16, G_RESTORE=True.
  Status done, 312/312, error None, 445 s wall (1.40 s/frame). Frames: clips/clip_v6/frames/f_0000..f_0311.png,
  312 files, none missing, none zero-size, all 1920x1080.
- Mux: e20/mux_v6.sh (copy of e19/mux_v5.sh; absolute paths, -n in place of -y, same settings and v4 grade).
  Maria_clip_v6.mp4 14,226,952 B, 13.0 s, 312 frames. Maria_clip_v6_grade.mp4 8,784,760 B, 13.0 s, 312 frames.
  h264 1920x1080 yuv420p 24 fps. ffmpeg "png chunk too big" x2 (benign, as E19).
- QC (grade): PASS with warnings (target reel); only warning: no audio stream.
  Sheet: clips/qc/Maria_clip_v6_grade.sheet.jpg. No dropped, black or broken frame on the sheet; blink at ~8.1 s is the sequence blink.
- End state (verified, read-only): LS_V3Proof @150, world /Temp/Untitled_1; face leader SkeletalMeshComponent0.
  Capture (189.17,-24.63,145.40) yaw 172 fov 19 PERSPECTIVE PRM_RENDER_SCENE_PRIMITIVES. CLIP_HANDLE None.
  Dirty: M_H4_Cloth, /Temp/Untitled_1. Mask ON (Texture2D_14). Blouse v20, Cardigan v17, Trousers v16, Footwear v14.
- No refused call. No crash. No save, no map change.
