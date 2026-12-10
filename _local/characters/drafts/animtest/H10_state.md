- 02:09:03 H10 start. Read BRIEF, REBUILD H6-H9, H9_state, scripts. Shot method = h6/clip_h6.py G_FRAMES [0,311] (final CAM), Face leader mode, LS_Clip24.
- 02:11:21 step 1: MI_H8_Blouse_A parent /Game/_Local/Garments/v11/Mat/M_H5_ClothTri. Overrides: Color lin (0.64,0.52,0.31), Fuzz (0.12,0.11,0.09), Sharp 4, Tile 80, NormalStrength 1.2, ColorVar .15, Sheen 0, Roughness .86, Spec .30. Base colour = Color * lerp(1, weave height, ColorVar): ColorVar is grey only, adds no yellow. Sheen 0 = Fuzz unused.
- 02:11:21 step 2: duplicates of A, only Color changed: C1 sRGB(220,208,186) lin (0.7157,0.6308,0.4910); C2 sRGB(230,224,210) lin (0.7913,0.7454,0.6445); C3 sRGB(221,215,201) lin (0.7231,0.6795,0.5841). Saved MI_H10_Blouse_C1/C2/C3 (save_asset only_if_is_dirty=False, one per call, all True).
- 02:11:21 step 3: shots h6/clip_h6.py G_FRAMES [0,311], default final CAM, TICKS 3 WARM 16, G_MAKE_SEQ True (LS_Clip24, Face leader), G_RESTORE False -> clips/h10_colour/<A|C1|C2|C3>/f_0000.png, f_0311.png. A vs v2b frames mean diff 0.18 / 0.38 (same method). Set tool h10/blouse10.py (G_BL A|C1|C2|C3).
- 02:11:21 step 4: h10/sheet10.py -> drafts/animtest/H10_blouse_colour.png (2640x620). Mean sRGB, lit blouse patch (f0 box 1200,830,1290,875; f311 box 1180,885,1260,925) / lit cardigan (f0 1480,880,1570,960; f311 1380,960,1460,1030):
  f0   A (193.0,181.3,150.6) max(219,210,189) | C1 (195.6,189.7,176.0) max(221,217,208) | C2 (199.4,196.9,189.4) max(224,222,217) | C3 (195.6,192.9,184.7) max(221,219,214) | cardigan (145.3,86.3,89.6) all
  f311 A (202.0,191.6,163.9) max(222,215,196) | C1 (204.6,199.4,187.1) max(224,220,211) | C2 (208.1,205.9,199.2) max(226,224,220) | C3 (204.6,202.2,194.9) max(223,222,216) | cardigan (158.0,100.6,104.0) all
  R-B in render f311: A 38, C1 18, C3 10, C2 9. No clip at 255; weave visible in all.
- 02:11:21 step 5: restore. Blouse A (MI_H8_Blouse_A x2 + MI_H6_BlouseButton). v3.use_seq(v3k path) + set_frame(150) (first try passed a bad path and failed after it removed LS_V3Proof bindings; the second call rebuilt and saved LS_V3Proof as usual). Face ANIMATION_BLUEPRINT leader SkeletalMeshComponent0 head (3.320,0.527,142.871). Lights Key 168 Fill 44 FillR 48 Rim 48 N3_Back 70 Backdrop 25, eye light 11. CLIP_HANDLE None. Dirty content only M_H4_Cloth; dirty map /Temp/Untitled_1 (transient).
- 02:12:24 B1 start. h10/imp10.py, h10/rb10.py = copies of h6 imp/rb with v13 paths.
- 02:13:06 B1 step 1: imported + saved SKM_Maria_Trousers/Blouse/Cardigan_v13 (deferred, h10/imp10.py). Read-back: Trousers 22428 tris / 13082 verts (render 14277), slots M_trousers,M_waistband; Blouse 18776 / 11811 (12458), M_blouse,M_collar,M_btn_b; Cardigan 53252 / 26636 (35048), M_cardigan,M_rib,M_btn_c. Skeleton metahuman_base_skel, COMPUTE_NORMALS + MIKK. Slot order = v12. Dirty only M_H4_Cloth.
- 02:0x B1 step 2: swap10.py v13 on H4_Trousers/Blouse/Cardigan (C1 blouse x2 + button; MI_H5 trousers/cardigan). Leader AnimDriver; garment bones = driver + 6 z (neck_01, clavicle_l, hand_r).
- 02:1x B1 step 3a/3b: clip frames 0,96,156,192,216,240,311 and close shots c311_* and c216_* in clips/h10_v13/.
- 02:16 B1 step 3c: H10_v13_compare.png (v12+A against v13+C1, f0 and f311, full-pixel crops).
- 02:16 B1 step 4: faults: cardigan pokes through her LEFT collar leaf at f311 (FAIL); grey/blue sliver inside far collar leaf at her right throat f311/f216 and in the V at f0 (FAIL); collar wide and stiff, stands off the neck; dark edge line on the leaves stays. v12 shoulder-top grey slivers gone.
- 02:17 B1 step 5: restore. v3.use_seq(v3k) + set_frame(150) OK (LS_V3Proof, 390). v13 + C1 stay on the actors. Face ANIMATION_BLUEPRINT leader SkeletalMeshComponent0. Lights Key 168 Fill 44 FillR 48 Rim 48 N3_Back 70 Backdrop 25 Eye 11. No tick handle. Dirty content only M_H4_Cloth. git status: 3 lines.
- 02:20 B2a step 1: v3k f311 (use_seq + set_frame). Shots diag/v_all_wide.png, diag/v_all.png (az -40, clavicle_l, dist 40).
- 02:21 B2a step 2: show-only omit shots v_no_blouse, v_no_cardigan, v_no_face, v_no_body; sheet v_diag_sheet.png. Read slots: Body slot1 'MaterialSlot' = None; Face 15 slots all set; blouse C1, C1, button.
- 02:21 B2a step 3: grey bit stays with blouse, cardigan or body hidden; it goes only with Face hidden. Face-only shots (v_face_only, v_face_only_front) show grey strap bands baked in the Face mesh chest skin. Cause = Face skin texture strap band, not a garment or empty slot.
- 02:22 B2a step 4: restore v3k f150. All components visible, Face/Body ANIMATION_BLUEPRINT leader SkeletalMeshComponent0, v13 + C1 on, capture back to scene primitives. Dirty only M_H4_Cloth. git status 3 lines. No repair applied.
- 02:40 C: v13b cardigan imported (deferred) as /Game/_Local/Garments/v13/SKM_Maria_Cardigan_v13b. Tris 52767, slots M_cardigan/M_rib/M_btn_c, skel metahuman_base_skel. Saved by path, .uasset 8,054,407 B.
- C: H4_Cardigan = v13b + MI_H5_Cardigan/CardiganRib/Button, leader AnimDriver (driver + 6 z holds). Trousers/Blouse v13, blouse C1.
- C: clip proofs f0/156/216/240/264/288/311 + c311_*/c0_* close shots in clips/h10_v13b.
- C: verdict: f0-f288 clean. f311 FAIL: 2 pink specks through left collar leaf (full 1200,912 and 1185,940). c311_shoulder_left and c311_shoulder_right show the same speck. c0_* clean.
- 02:44 C: end state: v3k f150, Face/Body leader mode, all visible, Studio_Capture scene primitives. Dirty: only M_H4_Cloth (not saved).
- 02:45 D: face_mode anim, LS_Clip24_Blink. Render clip v3 (v13 trousers, blouse C1, v13b cardigan) to clips/v3_frames, 312 frames, 455 s, error null.
- 02:53 D: restore v3k f150, face_mode leader. Face/Body ANIMATION_BLUEPRINT leader SkeletalMeshComponent0, all visible, Studio_Capture scene primitives. Dirty: only M_H4_Cloth.
- 02:54 D: mux h10/mux_v3.sh -> Maria_clip_v3.mp4 (25,413,176 B) + Maria_clip_v3_grade.mp4 (14,111,008 B), 312 frames, 13.0 s each. Contact drafts/animtest/H10_v3_contact.png.
- 02:55 D: check: 312 frames, none black or 0 B. Blinks closed at f66, f145, f203, f297. Pink specks on left collar leaf f295 (faint) to f311.
02:59 E1 import v13c done (02:55): /Game/_Local/Garments/v13/SKM_Maria_Cardigan_v13c, tris 52337, slots M_cardigan/M_rib/M_btn_c, uasset 8,071,875 B. v13 and v13b unchanged.
02:59 E2 swap: H4_Cardigan = v13c + MI_H5_Cardigan/CardiganRib/Button, leader SkeletalMeshComponent0. Trousers v13, blouse C1 unchanged.
02:59 E3 proofs: clips/h10_v13c f_0000..f_0311 (9) + c0/c300/c311 x collar_front/shoulder_left/shoulder_right/nape (12).
02:59 E4 verdict: pink through leaf NO in all 21 (v13b specks f296-f311 gone). Her right side clean. NEW FAULT f0 only: skin hole ~10x6 px at (1365-1375, 812-820), her LEFT shoulder back, past collar edge. Nape and collar shots clean.
02:59 E5 end state: v13c on actor, pose v3k f150, Face leader, all visible, capture scene primitives. Dirty: only M_H4_Cloth (not saved).
03:05 F1 state confirmed: cardigan v13c + MI_H5_Cardigan/CardiganRib/Button; trousers v13; blouse v13 MI_H10_Blouse_C1 x2 + MI_H6_BlouseButton.
03:05 F2 render: H9 recipe (LS_Clip24_Blink, Face anim, G_MAKE_SEQ False, ticks 3, warm 16), G_FRAMES 240-311 -> clips/v3c_frames, 72/72, 104 s, error null.
03:05 F2 match vs v3_frames: camera + eye point identical (f309-311 meta same). Face, expression and blink same (face diff = noise). GROOM HAIR differs (her left side, image right) at all frames 240-311: hair sim history differs from full run.
03:05 F3 end state: LS_V3Proof f150 (v3k), Face+Body leader SkeletalMeshComponent0, all visible, capture scene primitives, v13c on actor. Dirty: only M_H4_Cloth (not saved).
