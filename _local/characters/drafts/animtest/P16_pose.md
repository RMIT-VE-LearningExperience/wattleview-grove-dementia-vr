# P16 — v3n sway-back kyphotic stance (pose only, on v3k + v3m arms)

Date: 2026-11-24. Editor UE 5.7.4, /Temp/Untitled_1. Pose only: no mesh, garment, material, skeleton, map or bone-scale change (head 0.94 kept).

## Assets (save_asset(path, only_if_is_dirty=False))

| Asset | .uasset mtime |
|---|---|
| /Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3n (391 keys @30 fps, 342 tracks, 13.0 s) | 2026-11-24 05:32:00 |
| /Game/_Local/Clip/LS_Clip24_v3n (AnimDriver = v3n) | 2026-11-24 05:32:04 |
| /Game/_Local/Clip/LS_Clip24_Blink_v3n (AnimDriver = v3n, Face = AS_H9_FaceClip) | 2026-11-24 05:32:04 |

## Offsets (final = run6; degrees, world axes, children follow; gen_n.py)

pelvis -10 (posterior tilt; thighs then get leg_lean 2 about her right axis, feet reset to v3k world rot), spine_01 -4, spine_02 -5
(lumbar extension 9 total), spine_03 +10, spine_04 +12, spine_05 +8 (thoracic 30), neck_01 0, neck_02 cancels 1.0 of the pitch,
head back to its v3k world rotation (gaze level as v3k). Arms as v3m except ext_l 3 / ext_r 3 (v3m 6 / 7): clav_prot L 6.5 / R 10,
drop 3, add L 3.5 / R 2.5. Fingers, finger/wrist life, breath, feet lock: as v3m. Pelvis 1.9 cm more forward over ankles than v3k.

Runs (f150): run1 neck_01 0 CVA 33.8. run2/3/4 neck_01 -8/-13/-15: CVA 37-38, but run3/4 make dark slits and a grey gap in the
back collar (nape rule FAIL). run5 (neck_01 -4, share 1.6, spine_05 14): collar slits stay. run6 (spine_05 8, neck_01 0,
share 1.0): collar clean as v3m. The spine_05 / neck_01 step makes the collar break, so run6 stops below the CVA target.

## Measures f150 (A15 method)

| Measure | v3k | v3m | v3n | Target |
|---|---|---|---|---|
| Stature | 154.7 | 154.0 | 154.0 | 152.5-155 ok |
| Trunk lean | 1.4 | 5.0 | -0.1 | 0-4 edge |
| Surface kyphosis | 7.0 | 10.9 | 18.9 | >=18 ok |
| Occiput to wall | 12.8-13.7 | 14.0 | 10.7 | <=11 ok |
| Buttock behind upper back | 4.9 | 3.2 | 0.7 | <=1 ok |
| CVA | 41.2 | 35.5 | 37.2 | 38-46 FAIL (-0.8) |
| Protraction L/R (A15 world / body) | 2.0/-0.4 ; 0.4/1.1 | 4.5/3.0 ; 3.1/4.6 | 0.5/-1.0 ; -1.2/0.3 | - |
| Abduction L/R (A15 / body) | 14.8/15.3 ; 16.5/16.0 | 12.2/12.1 ; 12.9/13.8 | 13.1/11.4 ; 12.9/13.6 | - |
| Wrist fwd of hip L/R (body) | 7.4/6.4 | 5.6/4.5 | 3.6/3.3 | 0-6 ok |
| Hand-thigh gap | 0.2-2.8 | 0.2 | not measured | - |
| Elbows L/R | 17.6/13.8 | 17.6/13.8 | 17.6/13.8 | - |
| Knees L/R | 8.7/7.0 | 8.7/7.0 | 8.7/7.0 | 8-10: R FAIL |
| Pelvis tilt (bone offset) | 0 | -3 | -10 | 8-10 ok |
| Sole vs floor | feet locked | same | same (foot z = v3k, floor 4.907) | ok |

f0: stature 153.7, CVA 35.8, kyph 20.7, occiput 11.0, butt 0.7, lean 0.7, knees 9.9/8.0.
f240: stature 153.8, CVA 40.2, kyph 20.3, occiput 11.0, butt 0.8, lean 0.8, knees 9.3/6.6.
Note: f150.json bones were later overwritten with stale (f240) bones, because a15_bones reads before the pose updates when the
previous call was at another frame. The f150 column above is the first run6 pass (previous call at f150). p16_measures.json f150 is stale.

## Faults (lit stills)

1. Left armpit grey patch at f0/f150/f240: still there. Show-only test (p16_armpit_test.png): cardigan only = clean,
   cardigan+blouse = clean, cardigan+body = grey patch. So the BODY mesh shows through the cardigan. Clavicle/abduction tweak not tried (time box).
2. Nape/collar: clean at f0, f150, f240, f260 (largest head turn, yaw 18.5). Same small skin poke at the collar top edge as v3m. Minor.
3. Dark specks on trousers (back right thigh), shade line under bust: as v3k/v3m (garment).
4. Waist/hem: no new crossing seen at contact-sheet scale (front/left/right/back). Not checked at full size.
5. CVA 37.2 below 38 and right knee 7.0 below 8: stopped below targets for the nape rule / knee untouched.

## State-changing calls and restores

| Call | Restore | Verified |
|---|---|---|
| Created + saved v3n anim, LS_Clip24_v3n, LS_Clip24_Blink_v3n | none (new assets) | files exist |
| Bakes run1-run6 into v3n (unsaved), final bake with save | none | saved True |
| Opened LS_Clip24_v3n frames 0/150/240/260 | opened LS_V3Proof frame 150 | yes, v3k |
| Studio_Capture props (A15 method, show-only tests) | p16_restore() from P16_CAP0 | loc (189.17,-24.63,145.40), yaw 172, PERSPECTIVE, ortho 1536, FINAL_COLOR_LDR, PRM_RENDER_SCENE_PRIMITIVES, flags [], RT2D_3, cef/com False, aprs True |
| Face component | h9/face_mode.py G_FACE_MODE='leader' | leader SkeletalMeshComponent0 |

End: dirty = M_H4_Cloth, /Temp/Untitled_1. Floor 4.907. 4 garments visible. CLIP_HANDLE None. Lights untouched.

## Clip render recipe for v3n (editor Python)

1. `G_FACE_MODE='anim'`; exec `_local/characters/scripts/v3_scratch/p16/face_mode_v3n.py` (opens /Game/_Local/Clip/LS_Clip24_Blink_v3n).
2. `G_MAKE_SEQ=False; G_RUN=<name>; G_OUTD=<out dir>; G_FRAMES=312; G_TICKS=3; G_WARM=16; G_RESTORE=True`; exec `e14/clip14e.py`.
3. After it: `G_FACE_MODE='leader'`; exec `h9/face_mode.py`.

## Files

Stills `_local/characters/clips/p16_pose/`: a_f{0,150,240}_{front,left,right,back,q3p}.png, m_a_f*.png, nape_r6_f{0,150,240,260}.png
(+ nape_r2..r5, nape_v3m_f150), pit_*.png, p16_armpit_test.png, p16_contact.png, p16_before_after_left.png, f*.json, p16_measures.json.
Scripts `_local/characters/scripts/v3_scratch/p16/`: fk.py, hier.json, gen_n.py, bake_v3n.py, seq_v3n.py, face_mode_v3n.py, p16.py,
meas_v3n.py, bodyf.py, sweep.py, sel.py, headturn.py; logs gen_n_run1..6.txt. Keys: `v3_scratch/data/p16/keys_v3n.{npy,json}`.
