# E14 state (helper E14: v14 import, footwear, proofs, 3-shot stills)

- 04:20:36 start. Read BRIEF tail, H10_state, H14_state, imp10/swap10/rb10/face_mode/clip14/full14, v14 NOTES, footwear NOTES.
- 04:21 Step 1: deferred import (e14/imp14.py, copy of h10/imp10.py, v14 paths), one per call, saved by path (True, True). Read-back (e14/rb14.py): /Game/_Local/Garments/v14/SKM_Maria_Blouse_v14 19003 tris (geoscript), 11891 verts (render 12546), slots M_blouse/M_collar/M_btn_b; /Game/_Local/Garments/v14/SKM_Maria_Cardigan_v14 49994 tris, 25018 verts (render 32430), slots M_cardigan/M_rib/M_btn_c. Skeleton metahuman_base_skel, COMPUTE_NORMALS + MIKK. G_SHOTS14 popped; G_SRC_DIR set to v14/export.
- 04:23 Step 2: swap14.py: H4_Blouse = Blouse_v14 + MI_H10_Blouse_C1 x2 + MI_H6_BlouseButton; H4_Cardigan = Cardigan_v14 + MI_H5_Cardigan/CardiganRib/Button; leader AnimDriver, ch 110. Trousers v13. Star message 04:2x: footwear final (13048 tris), MI_V14_Slipper colour sRGB (104,82,82); UV cm/unit slipper 72.11 sole 49.95 sock 33.52.
- 04:23 Step 3: proofs e14/proof14.py (copy of f14/full14.py) + e14/shots_e14.py part garm, Face anim (LS_Clip24_Blink), ticks 3 warm 16: 38 shots in clips/e14_v14/ (25 s, error null).
- 04:25 Part 1 review done (all crops + hem/cuff at full size):
  - FAIL far collar leaf end at the V (her right): saw-tooth edge + skin slit in ALL 8 frames f0-f311 (crop_shoulder_right_0/1.png), not only f0-f156.
  - FAIL (new) dark jagged line along the cardigan neck edge under the leaf edge, her LEFT shoulder, all 8 frames (crop_shoulder_left_0/1.png); also thinner on her right shoulder.
  - FAIL (small) stand-end notch at both sides of the V in the front view, all frames (crop_collar_front_0/1.png).
  - PASS pink cardigan specks through her LEFT leaf at f296-f311: gone (crop_shoulder_left_1.png).
  - PASS skin hole at her LEFT shoulder back at f0: gone (f000_shoulder_left.png, f000_nape.png).
  - Known, small: nape fold scallops; open dark fold end at the right back shoulder (crop_nape_0.png).
  - Hem: 4 cm rib reads OK; ledge at band top visible (f000_hem_front.png). Cuff: step + bulge roll, ragged bottom edge (f240_cuff_r.png).
- 04:25 Part 2 start. Footwear FBX mtime 04:21:52 (> 3 min). NOTES.md has no "Draft".
- 04:26 Step 4: footwear deferred import (imp14.py, G_KIND Footwear, COMPUTE_NORMALS + MIKK) -> /Game/_Local/Garments/v14/SKM_Maria_Footwear_v14, save True. Read back: 13048 tris, 6828 verts (render 9303), slots M_slipper/M_sole/M_sock, skeleton metahuman_base_skel.
- 04:26 Step 5: MIs (mi14.py, parent M_H5_ClothTri untouched), each saved True:
  MI_V14_Slipper Color lin(104,82,82)=(0.138,0.084,0.084) Sheen 0.15 Rough 0.9 Tile 260 weave Normal 0.35 ColorVar 0.12;
  MI_V14_Sole lin(60,48,46) Rough 0.8 ColorVar 0 Normal 0.05 Tile 100; MI_V14_Sock lin(222,214,198) knit Tile 140 Normal 0.7 Rough 0.85.
  Note: M_H5_ClothTri is triplanar in world space (Tile = repeats per metre), so the UV cm/unit numbers do not apply.
- 04:27 Step 6: H4_Footwear spawned (foot14.py): loc (0,0,6) yaw -90 = H4_Trousers, leader AnimDriver, ch 0+1, cast shadow on, 3 MIs.
- 04:27 Step 7: sole14f.py (LBS of rest verts). Lowest slipper world z f0 4.957, f240 4.957 (point (17.2,-3.6)). Skin min was 6.005 -> sole 1.05 cm under the skin.
  Studio_Floor z 6.055 -> 4.907. f240: sink 0.05 (limit 0.1), float 0 (limit 0.3). PASS.
- 04:28 Step 8: feet proofs (shots_e14 feet + proof14) f0/f240: front, 3q left, side at floor, back. Looked at full size.
  PASS no bare foot or toe through the slipper; PASS no skin gap sock/hem (oat sock band shows at heel, reads as sock); PASS no float, no sink (side view).
  FAIL (small) contact shadow: no visible soft contact shadow under the soles; only the dark sole edge grounds them.
  Look: slipper colour reads dusty pink (close to the cardigan) in the studio light, not mauve-brown; toe box/heel square and boxy (known); sole shelf at inner arch not visible in these views; trouser hem at the throat: no visible crossing.
- 04:28 Part 3: e14/clip14e.py = clip14.py copy, GAR + H4_Footwear (only change).
- 04:29 Step 9: face_mode anim; clip14e.py (default table, G_SHOTS14 popped, G_MAKE_SEQ False, ticks 3, warm 16, restore True) -> clips/e14_v14/shots f_0000..f_0311 (9 frames), status done, 1.42 s/frame. c14_shots and b14_bg not touched.
- Note: the log times 04:26-04:28 for steps 4-8 were corrected at 04:30 (they were written late from memory; the real clock is from `date`).
- 04:30 Step 9 check: contact sheet clips/e14_v14/e14_contact.png; far-leaf 1:1 crops clips/e14_v14/e14_farleaf_shot3.png (f184, f240, f311). Far leaf (her right) saw-tooth stand end: FAIL in all 3.
- 04:31 Step 10: v3.use_seq(RT_AS_RelaxedIdle_R3_v3k) + set_frame(150) in one call -> LS_V3Proof, 390. face_mode leader. Read-back: dirty M_H4_Cloth only + map /Temp/Untitled_1; lights Key 168, Fill 44, Rim 48, FillR 48, N3_Back 70, H5_Backdrop 25, H7_EyeLight 11; floor z 4.907; H4_Footwear (v14 + 3 MI, leader AnimDriver), Blouse v14, Cardigan v14, Trousers v13; CLIP_HANDLE None.
- 04:31 git status: 3 expected lines. End. Crash count 1 of 3 (no new crash). No refused call.
- 04:33 Step A (star message): slipper colour. Patch slip_R (1035,953)-(1070,972), card (1000,300)-(1060,360) in shot-1 f0 (clip14e.py, frame 0, slip/tN). Before: slipper (154,126,123), card (152,92,97).
  - t1 Color (0.0623,0.0380,0.0380) Sheen 0 -> slipper (127.4,99.3,95.0).
  - t2 Color (0.0411,0.0239,0.0260) -> (117.4,89.6,86.4), R just outside 12.
  - t3 Color (0.0233,0.0143,0.0192) -> (107.5,83.0,81.8); card (151.7,92.2,96.5); R delta 44. PASS. Reads mauve-brown (slip/t3_feetzoom.png).
- 04:33 MI_V14_Slipper saved by path (True). Final: Color (0.0233,0.0143,0.0192,1), Sheen 0. Other params unchanged.
- 04:33 Step B: face_mode anim; clip14e.py (h14/clip14.py + H4_Footwear in GAR; plain clip14.py would hide the footwear) G_RUN v4, frames 0-311, ticks 3, warm 16, restore True -> clips/v4_frames. Started.
- 04:40 v4 render done: 312/312 frames in clips/v4_frames, wall 443.7 s (1.40 s/frame), error null. No missing, no 0-byte, no black frame (mean check every 24th + f311). Check sheet clips/e14_v14/v4_check4.png (f0, f96, f184, f311).
- 04:41 Restore: use_seq v3k + set_frame(150) in one call (LS_V3Proof, 390); face_mode leader. Dirty M_H4_Cloth only + /Temp/Untitled_1; lights unchanged; floor z 4.907; Blouse v14, Cardigan v14, Trousers v13, Footwear v14; CLIP_HANDLE None. git status: 3 expected lines. No refused call, no crash (1 of 3). End.
