# E18 — import cardigan v18, proofs on v3n

Date 2026-11-24. Editor UE 5.7.4, /Temp/Untitled_1 (not saved). No commit. No crash. No refused call.

## Asset
/Game/_Local/Garments/v18/SKM_Maria_Cardigan_v18 — .uasset 2026-11-24 06:47:50, 7.6 MB (save_asset only_if_is_dirty=False).
Deferred import e18/imp18.py (copy of e16/imp16.py, paths only): skeleton metahuman_base_skel, scale 1.0, convert_scene,
no materials/textures, no new skeleton, no physics asset, no morphs. Result e18/imp_Cardigan.txt = imported + done.
Render verts LOD0: v18 32426 vs v16 32414 (+12 split verts). 1 LOD, 3 slots, bounds y extent 16.58 vs 16.28.

## Material map (copied by slot from v16 mesh; on asset and actor)
M_cardigan -> v11/Mat/MI_H5_Cardigan, M_rib -> MI_H5_CardiganRib, M_btn_c -> MI_H5_Button.
Note: first set via `.materials` struct copies did not stick; the list via get/set_editor_property('materials') did.
Actor swap: e14/swap14.py with G_KINDS=('Cardigan',), G_MESH14 -> v18; leader SkeletalMeshComponent0 (AnimDriver).
Trousers/Blouse v16, Footwear v14 unchanged. Armpit mask r13e stays ON (Texture2D_11).

## Stills (_local/characters/clips/e18_proofs/), script e18/e18.py (e16.py with A15_OUT=e18_proofs)
a_f150_{front,left,right,back,q3p}.png, f150.json; e18_underbust_f{0,150,240}.png (E16 'underbust' cam);
e18_vneck_f150.png (key vneck = az 0, ortho 45, spine_05 z-14); e18_clipcam_f150.png (persp, cap props loc/yaw172/fov19);
e18_cmp_front.png, e18_cmp_underbust.png (e18/sheets18.py, panels 960 px).

## Faults seen (stills)
1. FAIL: blouse shows through the cardigan front at the lower bust, two large cream patches left and right of the
   top cardigan button, at f0, f150, f240 (worst f240). Visible in full front, right and q3p views.
2. Her left panel: horizontal ledge at upper bust with white specks, and a vertical row of white specks at the side.
3. Box plateau of v16 is gone. Bust is flatter and less defined than v16.
4. Back, hem, cuffs: no change seen against v16. Clip camera frame: no patch in frame (patches are below it).

## End state (verified, read-only)
LS_V3Proof @150; face_mode leader (SkeletalMeshComponent0). Dirty: M_H4_Cloth, /Temp/Untitled_1. CLIP_HANDLE None.
Capture (189.17,-24.63,145.40) yaw 172 fov 19 PERSPECTIVE, ortho 1536, FINAL_COLOR_LDR, RENDER_SCENE_PRIMITIVES, RT2D_3,
cef/com False, aprs True. H4_Cardigan = v18; mask ON.

## v17 (2026-11-24, second editor step)
- Deferred import of v17/MariaElder_Cardigan_v17.fbx (v18 options and material map; script e18/imp17.py). Saved /Game/_Local/Garments/v17/SKM_Maria_Cardigan_v17 at 06:51:08 (32408 verts, 1 LOD, metahuman_base_skel, no physics asset). The v18 asset stays.
- H4_Cardigan now carries v17 (MI_H5_Cardigan, MI_H5_CardiganRib, MI_H5_Button), leader AnimDriver. The armpit mask stays ON.
- Stills: e18_proofs/v17_* (a_f150 x5, underbust f0/f150/f240, vneck_f150, full_q3_f150). Sheets: v17_cmp_front.png, v17_cmp_underbust.png (v16 | v17 | v18).
- Look: no blouse or body shows through at any frame or view. The box plateau is gone (a faint vertical knit edge stays on the side front panel). A hard horizontal underbust fold stays at all frames. The bust shape is round, close to v16. The hem is the same as v16. Small dark knit-normal stripes show on the placket next to the top button. Nothing is worse than v16.
- Verdict: better than v18; not a full PASS because of the underbust fold.
- Bone dump (read-only, leader component space, 342 bones): export/garments/v17/ue_pose_v3n_f{0,150,240}.json and ue_refpose.json. The f150 head matches the independent a15 record e18_proofs/f150.json. Body component-to-world: loc (0,0,6), yaw -90.
- End state: LS_V3Proof at 150, face mode leader, capture props restored, CLIP_HANDLE None, dirty only M_H4_Cloth and /Temp/Untitled_1. No refused calls. No crash.
