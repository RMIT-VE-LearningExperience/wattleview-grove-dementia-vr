- 03:32 H11 (P14) start. Read BRIEF tail, H10_state, h6/clip_h6.py, h9/face_mode.py, h10/swap10.py, h10_v13c/frames_meta.json.
- 03:33 scene check: H4_Cardigan = SKM_Maria_Cardigan_v13c + MI_H5_Cardigan/CardiganRib/Button, blouse v13 C1 x2 + button, trousers v13, all leader AnimDriver. Body/Face ANIMATION_BLUEPRINT leader AnimDriver. LS_V3Proof f150. World /Temp/Untitled_1. No tick handle.
- 03:33 h11/pose11.py = copy of h6/clip_h6.py + read-only dump (get_socket_transform RTS_COMPONENT, all bones of cardigan, blouse, Body, Face; Studio_Capture transform/FOV/RT size) in the capture tick.
- 03:34 run: G_FRAMES [0,48,96,156,192,216,240,264,288,296,304,311], TICKS 3, WARM 16, G_MAKE_SEQ True (LS_Clip24 opened, not created), G_RESTORE False, Face leader. 12/12 done, error null, about 15 s. Out: garments/v14/ue_poses/pose_f*.json + shots/f_*.png.
- 03:35 checks: eye points = h10_v13c meta and = v3_frames meta (f296 off 0.04 cm, Face blink mode in final render). Head f192->f240 21.1 deg, f0->f311 19.1 deg. Garment bones = Body bones (0.000 cm). Shots vs h10_v13c: mean diff 0.2-0.4.
- 03:35 pose_ref.json: cardigan v13c ref pose from get_ref_pose_transform + compose_transforms (read-only).
- 03:35 restore: v3.use_seq(v3k) + set_frame(150) one call -> LS_V3Proof 390. face_mode leader: ANIMATION_BLUEPRINT, leader SkeletalMeshComponent0, head (3.320,0.527,142.871).
- 03:36 read-back: cardigan v13c + MI_H5 x3; blouse v13 C1 x2 + MI_H6_BlouseButton; trousers v13; Body/Face leader; all components + 6 grooms visible; capture PRM_RENDER_SCENE_PRIMITIVES; LS_V3Proof 150; lights Key 168 Fill 44 Rim 48 FillR 48 N3_Back 70 Backdrop 25 Eye 11; dirty content only M_H4_Cloth (not saved); dirty map /Temp/Untitled_1. One read-back call failed with empty output (no change made); split into two calls, both OK.
- 03:36 git status: 3 expected lines. No asset created or saved, except the usual LS_V3Proof re-save inside v3.use_seq.

## F14

Full-body proof pictures (look-only). Output: _local/characters/clips/f14_fullbody/ (F14_notes.md, f14_contact.png). Scripts: _local/characters/scripts/v3_scratch/f14/.
- 03:37 start. Step 1 facts: floor plane z 0, back wall x -300, no shoes (bare feet), head top about 159-160, sole about 6.4, R3N z 6.
- 03:39 batch A: 38 shots done, no error. full_az+180 black (camera behind back wall).
- 03:42 batch B: 4 shots (full_az+180_in, full_az+180_nopanels, feet_floor_az-90, feet_floor_az+000). Measured: feet float about 6 cm.
- 03:43 contact sheet f14_contact.png (42 tiles).
- 03:44 restore: v3.use_seq(v3k) + set_frame(150) one call; face_mode leader (ANIMATION_BLUEPRINT, leader SkeletalMeshComponent0).
- 03:45 read-back: cardigan v13c + MI_H5_Cardigan/CardiganRib/Button; trousers v13 MI_H5_Trousers x2; blouse v13 MI_H10_Blouse_C1 x2 + MI_H6_BlouseButton; R3N 8 prims all visible; capture PRM_RENDER_SCENE_PRIMITIVES, FOV 19, loc (189.17,-24.63,145.40) yaw 172, show-only empty; LS_V3Proof frame 150; lights Key 168 Fill 44 FillR 48 Rim 48 N3_Back 70 Backdrop 25 Eye 11; dirty content only M_H4_Cloth (not saved). One read-back call gave empty output (no change); split, all OK.
- 03:45 git status: 3 expected lines.
