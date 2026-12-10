- 2026-11-23 16:37 crash 1/3: Interchange FBX import (AssetImportTask + FbxImportUI) of Maria_Trousers_skinned.fbx run synchronously from the MCP game-thread task -> TaskGraph RecursionGuard assert. No crash report sent. Next: defer the import to a Slate post-tick callback.
- 2026-11-23 v3 status: garments imported and saved in /Game/_Local/Garments (3 meshes on metahuman_base_skel, 9 textures, MIs). Editor runs WITHOUT -EnablePlugins=MetaHumanCharacter after crash 1/3, so R3, the RT_AS_RelaxedIdle_R3 skeleton and the bruise texture settings (source T_Skin_V1_Body_BC_VT) do not load. Close of the editor was refused by the permission system. Soft bruise map ready: drafts/test/T_BodyBC_WristR_S.png (bruise_soft.py 0.266 0.385 110 0.95 0.6 21). Re-run bruise_probe.import_map after the restart.

## v3b status (2026-11-23, after the 18:40 time box)
STATUS: v3b proofs made (front, side, medium, hand) on RT_AS_RelaxedIdle_R3_v3d @150, garments HIDDEN (blocker), no groom. Not ready for the clip.
RATIOS: stature/head 6.99 | shoulder-joint breadth/head breadth 2.09 | neck/head breadth 0.74 (v3c; v3d neck bone scale x1.08/x1.06 -> est. 0.80-0.85, not measured)
- v3d: feet 15 cm apart, right foot 8 cm back; arms hang beside thighs; clavicles fwd 4 / down 5; neck_01/02 scaled 1.08/1.06, head compensated 0.94.
- Blockers: G_ garment actors render as collapsed slivers (likely skin/bone-index mismatch in the imported FBX); MI_Maria_Blouse4b fails to compile on M_GarmentTex. Groom asset None (needs MetaHuman build / sign-in).
- Open: feet sink below the floor plane in front and side; side backdrop still black; tone seam at shoulders (face-mesh neck/chest pinker than the body MID); neck wrinkles are in the texture (no MID parameter); gaze low, lids half closed; no bruise (no cuff, no texture).

## v3d garment bake test + corrections (2026-11-23, 18:36)

STATUS: v3d proofs written (v3d_proof_front/side/medium.png, RT_AS_RelaxedIdle_R3_v3d @150). Garments hidden. No groom. Not ready for the clip.

Garment bake (star chat 18:21, time box 19:10) - FAILED, stopped:
- garment_bake.py (G_CS = G_ref * inv(B_ref) * B_CS) evaluates exactly: read-back et 0.04 cm, er 0.
- Still broken: blouse at f150 pinched, cardigan at its own ref pose (deviation 0.00 from G_ref) still broken. So the mesh data is at fault (import: vertices/normals/skin weights), not the pose. Blouse 4b bounds e=(13.3, 9.4, 27.5): only 19 cm wide.
- Evidence (scratchpad v3): gb_front/side (no blouse), gc_front/side (f150 pinched), gd_ref_front (f100 narrow), ge_cardref_front (cardigan at ref, broken).
- Next: re-export the garments from the source (Marvelous / Blender) with the body A-pose bind and check the FBX before import. Blouse 3f stays the fallback.

Hair: not tried. R3 was already assembled in this editor session, and NOTES (targets_round1 l.122-124) says a groom shows only for the first assembly. -> "hair needs an editor restart". Editor runs WITH -EnablePlugins=MetaHumanCharacter.

Transient corrections (not saved, lost at editor restart):
- Pink patch: Body MID slot 0 had Basecolor Global Multiply (0.93,0.92,0.80) + Saturation -0.2, the Face MIDs had (1,1,1) + 0. Set the body to (1,1,1) + 0. Seam gone in front light. In the side key light the body still reads more orange than the face.
- Iris: Iris Color Multiply (0.55,0.36,0.22) -> (0.78,0.52,0.32); Primary Value 0.37 -> 0.48; Secondary Value 0.30 -> 0.40.
- G_ actors hidden. Tmp_BgLight cast_shadows False.
- Side frame: all studio lights + back wall rotated 90 deg about Z for the shot only, then put back. Grey wall now.
- Neck wrinkles: Normal Body Neck Main/Throat/Back + Normal Face Temporal Chin 1.0 -> 0.35 gave no visible change (neck_soft_medium.png). Put back to 1.0. The wrinkles are in the baked albedo/cavity, not in those masks.

Open: soft knees not done; feet sink below the floor; floor cast shadow in front; side body tone more orange than face; neck wrinkles; tiny dark marks on the chest centre (medium).
- 18:45 feet: at f150 ball_l z=-4.8, ball_r z=-5.9, foot_r z=0.4 (Studio_Floor top z=0.0). R3 actor raised to z=+6 (transient). Front, side and new v3d_proof_hand.png shot again; feet now stand on the floor.
- Step a numbers (stepa.txt): the garment ref scales are all 1.000, so this is not a scale x100 fault. Rotations and locations differ (for example upperarm_l: body (13.0,-2.0,115.0) vs garment (13.9,10.3,112.1)).
- Not done from star chat order 2: eye gaze and open lids, wrist bruise (no texture), M_GarmentTex error text.

## g5 cardigan Leader Pose test (2026-11-23, 18:40 order, stopped 18:52) - FAIL

STATUS: cardigan NOT correct. g5_test_front.png shows no cardigan (collapsed inside the body). Per the order: stopped, no other garments, no v3e proofs.

Proven (scratchpad v3: g5_*.txt / g5_*.png):
- Cardigan 3f asset ref bones == body ref bones (max 0.14 deg, 0 cm). Same 342 bone names, same index order.
- Cardigan renders correctly at its own ref pose (g5_ref_cardigan_front.png, g5_anim_alone.png).
- Leader Pose to a second cardigan of the same mesh: correct (g5_lp_self.png).
- Leader Pose to ANY body mesh collapses: AnimDriver @150 (g5_lp_alone.png) and TMP_BodyRef at ref pose (g5_lp_bodyref.png).
- CORRECTION of the 18:36 entry: "mesh data at fault / G_ref posed" is wrong. The step-a G_ref values were an evaluated pose, not the asset ref. The FBX, the bake and the animation are not the cause.

Tests after that (all FAIL, same collapsed image):
- 5a: new import of Maria_Cardigan_skinned_3f.fbx as /Game/_Local/Garments/Maria_Cardigan_skinned_5a on the PLUGIN skeleton /MetaHumanCharacter/Female/Medium/NormalWeight/Body/metahuman_base_skel (deferred, NOT saved). Materials copied from 3f. Leader Pose to AnimDriver: bone reads on the follower are correct (spine_05 z 113 = driver + 6), render still collapsed (g5a_px/ny/alone_px.png). So the skeleton asset is NOT the cause.
- AnimDriver visibility_based_anim_tick_option was already ALWAYS_TICK_POSE_AND_REFRESH_BONES. Not the cause.
- Single-node play of RT_AS_RelaxedIdle_R3_v3d on the cardigan: in the editor the anim is not evaluated (all bones at the component origin). Not usable without Sequencer.
- Note: three different states gave a pixel-identical capture (g5a_alone/tick/sn). The follower render may not refresh. Next check: a render-state refresh (mark_render_state_dirty / re-register) before the capture.

Remaining theories (not tested): the body leader mesh renders through a mesh deformer / skin cache path that the follower cannot share; or the follower render state is stale.
Proposed next fix: avoid Leader Pose. Bind the driver anim to the garment actors in LS_V3Proof (garment_bake.bind with the plain driver anim, since G_ref == B_ref), or Copy Pose in an AnimBP.

Transient state now (lost at editor restart):
- TMP_G5_CardRef (0,0,6) yaw -90: mesh 5a, single node, anim RT_AS_RelaxedIdle_R3_v3d, leader None, visible.
- TMP_G5_RefRead (0,150,6) leader TMP_G5_Lead; TMP_G5_Lead (0,400,6) hidden.
- R3 G_Trousers component invisible (hide loop). Body MID (1,1,1)/sat 0, iris tweaks, G_ actors hidden, Tmp_BgLight no shadows, R3 z=+6 - as in the 18:36 entry.
- Unsaved new asset: /Game/_Local/Garments/Maria_Cardigan_skinned_5a (3f materials set on it).

Hair: not tried. R3 was already assembled in this session -> "hair needs an editor restart (user's decision)".

## g6 star chat ladder (2026-11-23, ~19:00) - breaks at step 1; diagnosis changed

- Step 1 FAIL: clean transient P (R3 Body mesh BodyMesh_1, no anim, ref pose) at (0,-600,6) + clean Q (cardigan 3f, leader = P). Bone sockets P == Q exactly (spine_05, upperarm_l, hand_l). Render: Q collapsed (scratchpad v3 g6_l1_q.png, g6_l1_pq_y.png).
- Step 2: ref rotations already compared in g5 (max 0.14 deg over all 342 bones). Not the cause.
- No mesh deformer on P or Q.
- No-leader test: G_Cardigan bound to RT_AS_RelaxedIdle_R3_v3d in LS_V3Proof (garment_bake.bind, range 0-400; LS_V3Proof saved, _Local asset). Its own bones match the driver within 0.04 cm at f150. Render STILL collapsed (g6_seq_alone.png).
- New reading: the cardigan renders correctly ONLY when every skin matrix is identity (own ref pose, or leader = an identical cardigan at ref). Any other pose collapses it, with or without Leader Pose. That points to the skin weights / render bone map of the imported mesh (vertices bound to the wrong bone indices, for example root/ik bones); identity matrices hide such a fault. So "mesh data at fault" is BACK as the leading theory, but now at the skin-weight / bone-index level, not the ref pose.
- Decisive next check (not done, time box): in Blender, read the vertex groups of Maria_Cardigan_skinned_3f.fbx (names and the top groups by weight for a sleeve vertex); in UE, read the skin weights of one sleeve vertex (SkeletalMesh skin weight API) and compare bone names.
- Transient: TMP_G6_P, TMP_G6_Q, TMP_G5_CardRef hidden; G_Cardigan hidden (now driven by LS_V3Proof track, no leader).

### g6 addendum: Blender skin-weight check of Maria_Cardigan_skinned_3f.fbx
- Armature `root`, 341 bones. Mesh Maria_Cardigan, 10880 verts, 64 vertex groups, Armature modifier on `root`, 0 verts without a group.
- Sleeve-end verts: v9412 (x=-0.40) -> lowerarm_twist_01_r 0.74, lowerarm_twist_02_r 0.15, wrist_outer_r 0.11; v9928 (x=+0.41) -> lowerarm_twist_01_l 0.57, wrist_outer_l 0.32, lowerarm_twist_02_l 0.09. Chest vert v5348 -> spine_04 0.58, spine_03 0.35.
- Result: the FBX source weights are CORRECT. If the fault is in the weights, it comes from the UE import (bone index remap / render section bone map), not from the Blender export.
- Next check (not done): in UE, read the skin weights of the imported _3f mesh for the same sleeve vertex (SkeletalMesh skin weight API / SkinWeightProfile tools) and compare.

## g7 ROOT CAUSE + FIX (2026-11-23, 19:00) - cardigan CORRECT on the posed body
- Cause: the imported garment ref skeleton has root local scale 100 (Blender FBX unit scale); all other bones local scale 1 with translations in metres. So every cardigan bone has component-space scale 100; the Body has scale 1. Skin matrix = leader pose x inverse(garment ref) -> scale 0.01 -> the cardigan shrank into its bones ("collapse"). With a cardigan leader the scale cancels (lp_self intact). Measured: TMP_G5_Lead vs TMP_G6_P, 342 bones: dloc max 0.0001 cm, drot max 0.139 deg, dscale max 171.5.
- Not the cause (closed): skin weights (FBX weights correct), Leader Pose, required bones, tick options, skeleton asset.
- g5_map answer: the garment side read zero (get_socket_transform RTS_COMPONENT in the same call as set_leader_pose_component(None)).
- Fix (UE only, no re-export): duplicate 3f -> /Game/_Local/Garments/Maria_Cardigan_skinned_7b; unreal.SkeletonModifier: read all local transforms first, then top-down set root scale 1 and each child local translation x100, scale 1, set_bone_transform(name, t, move_children=True); commit_skeleton_to_skeletal_mesh. Globals after = Body ref (pelvis z 77.398, hand_l (38.60,12.08,82.75)). SAVED (save_asset only_if_is_dirty=False, file 19:00).
- First try _7a used move_children=False -> children keep globals -> broken bones. _7a is NOT saved; ignore it (not deleted per rules).
- Proof: transient TMP_G7_C (7b) at R3 Body transform, leader = AnimDriver component (the Body's own leader), frame 150. Bones C == Body exactly. Captures: g5_test_front.png, g5_test_side.png (correct fit, sleeves follow the arms). g5_test_back.png is black (camera behind the wall, no value). Scratchpad v3: g7_q_alone.png (7b on body at ref pose, intact).
- Old test actors TMP_G5_*, TMP_G6_*, TMP_G7_P/Q hidden (transient).
- Open: the cardigan material looks patchy grey (look issue, separate). Blouse and trousers very probably have the same root scale 100 -> same fix.

## g7b blouse + trousers (2026-11-23, 19:10) - all three garments CORRECT on the posed body
- Blouse 4b and Trousers had the same root local scale 100 (342 bones each). Same SkeletonModifier fix (script scratchpad v3/g7_fixc.py): new assets /Game/_Local/Garments/Maria_Blouse_skinned_7b and Maria_Trousers_skinned_7b, both SAVED. Globals after = Body ref (pelvis z 77.398, foot_l (12.58,-0.36,1.45)).
- Transient TMP_G7_B (blouse 7b) and TMP_G7_T (trousers 7b), leader = AnimDriver component, at the R3 Body transform. Frame 150: hand_l and foot_l of C, B, T = Body exactly.
- Captures: g7_all_front.png, g7_all_side.png (all three garments on Maria, frame 150). Fit and pose are correct.
- Look faults (separate from the fit): all garment materials read flat grey with patchy UV-island tones; trousers show a noisy dark speckle area on the left thigh and shin; the cardigan front edges hang open. Texture/material work, not skinning.
- Not done (order rules): LS_V3Proof still binds the old meshes (G_Cardigan = 3f). Swap to the _7b meshes needs the star chat's go, because it changes the saved sequence.

## g8 materials (2026-11-23, 19:05) - colours CORRECT
- Probe: MI_Maria_* -> M_GarmentTex (BaseColor/Normal/Roughness params set, textures correct: cardigan base texture is dusty rose). The render was still grey and patchy, so the fault is in M_GarmentTex (very probably the normal path). Not repaired; left as it is.
- New plain material /Game/_Local/Garments/Mat/M_GarmentPlain (BaseColor texture param -> base colour, roughness 0.9, no normal, skeletal usage). Instances MI_Cardigan_Plain, MI_Blouse4b_Plain, MI_Trousers_Plain. All SAVED.
- Set on the transient TMP_G7_C/B/T slot 0 (buttons unchanged). Capture g8_plain_front.png: dusty-rose cardigan, cream blouse, dark brown-black trousers; the trousers speckle is gone.

## v3e proofs (2026-11-23 19:10)

- Posture step SKIPPED: the v3d posture/bscale dicts are not on disk (inline bake), so a safe re-bake exceeds the 10 min box. Anim is still RT_AS_RelaxedIdle_R3_v3 at f150.
- Garments: TMP_G7_C/B/T (the _7b meshes) with M_GarmentPlain MIs, transient. Script: scratchpad v3/v3e_proof.py.
- Files: v3e_proof_front.png, v3e_proof_side.png, v3e_proof_medium.png, v3e_proof_hand.png.
- Measures f150: head top ~153 cm (head bone + 18 fallback), pelvis 81.8, hand_r z 76.6, hand_l z 74.8, balls z 0.1/1.2 (soles on floor).
- Pass: head level, soles on floor, colours, medium headroom ~6 %, garments follow the body.
- Fail (posture, not fixed): hands in front of the thighs with palms forward, fingers spread; trunk leans forward in the side view (more than a small age curve).
- Look faults: cardigan has a vertical ridge on her left front and lumpy upper arms; cardigan back stands off (accepted, not fixed); slight wrist gap at the right cuff.
- Clip NOT rendered. Waiting for the star chat go.

## Star 19:04 message (arrived late) — LS check
- LS_V3Proof binds AnimDriver (v3d), G_Cardigan (v3d) and G_Blouse (RT_GarmentPose_f150). G_Cardigan/G_Blouse/G_Trousers actors are hidden (old 3f/4b/orig meshes).
- TMP_G7_C/B/T follow AnimDriver by Leader Pose: garment hand_r == body hand_r exactly. No double drive, so LS_V3Proof is NOT changed or saved.
- Note: the proofs show v3d (the LS anim), not v3.
- Hand values at f30 == f150 to 6 decimals: either the idle hand is still, or set_frame needs an editor tick before a read. Check motion on the clip.

## Clip v3, bruise, hem (19:10-19:20)
- Clip v3: MariaElder_animtest_v3.mp4 (1920x1080, 30 fps, 360 frames: front 0-119, medium 120-269, hands 270-359), sheet MariaElder_animtest_v3_sheet.jpg. Frames in frames_v3/. Render 240 s (Slate post-tick, set_frame and capture on separate ticks). Motion is small: v3d has no head keys, so only the breath shows.
- Bruise (T_BodyBC_WristR_S, already on the R3 Body MID 'Basecolor VT'; no import needed): NOT VISIBLE. Proofs v3e_bruise_wristR_a/b (sleeved) and v3e_bruise_diag_noSleeve_a/b (cardigan + blouse hidden for the shot only) show no mark on the right wrist or forearm. Texture settings match the original (VT, sRGB off, 2048). MID slot 0 points at the S map. So the painted UV spot (0.266, 0.385) is not on the visible right wrist, or the mark is too faint. Next step (not done): a diagnostic map on the right forearm UV (u 0.27-0.30) as bruise/NOTES.md says, then repaint.
- T_BodyBC_WristR_H tested (v3e_bruiseH_noSleeve_a/b): it changes the whole body to a dark brown tone (painted on a different base) and shows no bruise either. S is set back (checked).
- Hem white strip: NOT a slot fault. TMP_G7_C slot 0 = MI_Cardigan_Plain, slot 1 = MI_Cardigan_Button (correct); TMP_G7_B slot 0 = MI_Blouse4b_Plain, slot 1 = MI_Blouse_Button. The strip (v3e_hem_a/b) is on the cardigan body surface at the bottom-button corner: a pale texture/UV-seam patch in the base colour. Item stopped by order.
- Transient state now: TMP_G7_C, TMP_G7_B, TMP_G7_T visible (Leader Pose to AnimDriver); TMP_G5_CardRef, TMP_G5_RefRead, TMP_G5_Lead, TMP_G6_P, TMP_G6_Q, TMP_G7_P, TMP_G7_Q hidden; G_Cardigan, G_Blouse, G_Trousers hidden; R3 Body MID Basecolor VT = /Game/_Local/Probe/T_BodyBC_WristR_S; Studio_Capture camera. Nothing saved.

## v3e / v3f (19:16 order: head level, hands at thigh seam)
- RESULT: /Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3f (saved, only_if_is_dirty=False). Source v3d + level head keys (flex 4/neck_02 2 at 0-2 s, 0 at 3.5-8.5 s, flex 1 + turn -12 / neck_02 -5 from 10 s) + hand fix (wrist onto forearm ~9-10 deg, forearm twist l -6.8 / r +5.9 deg, finger curl index 12/18/10, middle 15/22/12, ring 18/24/12, pinky 20/26/12).
- Proofs (good): v3e_v3f_t085_{front,side,medium,hand}.png and v3e_v3f_t115_*.png. Probe at 11.5 s: head z 135.1, hand_r z 75.4 (v3d range).
- DO NOT USE: RT_AS_RelaxedIdle_R3_v3e (no tfix, head +12 cm) and _v3e_hands (offset applied twice, head at rest height 159.6). Proofs v3e_t085_* / v3e_t115_* are from the faulty state.
- Cause: a re-key through get_bone_poses_for_time + set_bone_track_keys adds a constant per-bone translation offset (pelvis +9.67 cm z). Fix: subtract pb.trans_delta(rekeyed, 0.0) with pb.SRC = bake source.
- Sequencer fault: set_frame alone in a later MCP call changes the time but not the pose. Rebuild with v3.use_seq(anim) + set_frame in one call, read/shoot in the next call. Clip v3 (post-tick set_frame) can therefore be a static pose.
- Not done: trunk upright (over the 10 min box). Side view still leans forward; hands sit a little in front of the thigh, not on the seam.
