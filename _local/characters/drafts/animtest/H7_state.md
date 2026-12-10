# H7 state log (2026-11-24)

- 01:14:19 step 0: map /Temp/Untitled_1; v12 meshes on H4_Trousers/Blouse/Cardigan; dirty only M_H4_Cloth; Key 168, Fill 44, FillR 48, Rim 48, N3_Back 70, H5_Backdrop 25; no H7_EyeLight; CLIP_HANDLE None; G_HIDE_BODY False; head (3.320,0.527,142.871). State OK, no repair.
- 01:15:02 step 1a: proof run v2_frames f0/156/311 (clip_h6.py, final CAM table, TICKS 3, WARM 16), 1.44 s/frame. Looked: clothes v12, hair, brows, backdrop all present. Known faults seen: grey Face band at shoulder tops (both frames), cream collar flat-ish; eyes dark.
- 01:23:31 step 1b: full run v2_frames 312/312 done, 449.5 s wall, 1.43 s/frame, no error; 312 PNG, none under 100 KB. Driver restored LS_V3Proof f150.
- 01:24:01 V2 MUX DONE: Maria_clip_v2.mp4 (crf16, 25.2 MB) + Maria_clip_v2_grade.mp4 (crf20 slow, 14.2 MB); contact H7_v2_contact.png
V2 MUX DONE 01:24:01
- 01:24:11 step 1c: looked at contact sheet + f078, f234 full size (f0/156/311 looked at in step 1a). Clothes, hair, brows, backdrop present all through. Faults: grey Face band at shoulder tops (her left, behind collar) every frame; collar smooth like card; eyes dark, small catchlight; no blink; olive patch left jaw; red mottled neck.
- 01:25:46 step 3: H7_EyeLight SpotLight made (eyelight.py). B tries: 40 cd diff 0.2 = +19%/+14% face (too strong); 15 cd diff 0.05 = +4.1%/+3.1%; final B 11 cd diff 0.05.
- 01:26:31 step 3 done. H7_EyeLight = SpotLight at (184.33, -75.16, 158.33), rot pitch -3.17 yaw 156.04 (aimed at eye midpoint of f0/f311 (11.06, 1.83, 147.83)); position = midpoint of START cam (179.5,-125.7,143.25) and END cam (189.17,-24.63,145.4) + 14 cm up; candelas, cone 4/9, source radius 1, soft radius 0, no shadows, lighting channel 1 only, colour (1,0.97,0.93), attenuation 400, diffuse_scale 0.05, specular_scale 1.0.
  A = 0 cd. B = 11 cd (face luma +3.05% f0 / +2.31% f311). C = 22 cd (+5.88% / +4.46%). Files H7_eye_<A|B|C>_f000/f311.png, H7_eye_crops_f000/f311.png (A/B/C stacked, 600x220 at 2x). Variant pictures made with clip_h6.py runs h7_eye_A/B/C (frames 0, 311; A matches v2 frames, mean diff < 0.5/255).
  Pick: B looks most natural (iris lighter, wet lower lid line, sockets keep their shade). C starts to fill the under-eye shadow and flattens the face. In f0 (3/4 side) the effect is small at any level.
  Light left at 0 cd (off). Dirty still only M_H4_Cloth. Face mesh = /Engine/Transient ... MetaHumanCharacterEditorSubsystem_0.FaceMesh_0 (transient, not a saved asset).
- 01:26:55 end-state check before step 4: v3k f150 set (use_seq+set_frame), head (3.320,0.527,142.871); lights Key 168, Fill 44, FillR 48, Rim 48, N3_Back 70, H5_Backdrop 25, H7_EyeLight 0; CLIP_HANDLE None; G_HIDE_BODY False; v12 on H4_*; dirty only M_H4_Cloth; map /Temp/Untitled_1; git status = the 3 lines.
- 01:27:33 step 4: exp_face.py (deferred post-tick, AssetExportTask + SkeletalMeshExporterFBX, binary, no morphs/LOD/vcol/collision) on the transient FaceMesh_0 -> _local/characters/export/MariaElder_R3N_face.fbx (4,249,312 bytes, Kaydara binary). result True, no errors. Dirty after: only M_H4_Cloth. Head socket unchanged.
FACE FBX DONE 01:27:33
- 01:27:33 END: git status = 3 lines; all end-state items hold.
