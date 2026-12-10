# P15 — v3m elderly posture (pose only, additive on v3k)

Date: 2026-11-24. Editor UE 5.7.4, /Temp/Untitled_1. Pose only: no mesh, garment, skeleton or map change.

## Assets (saved with save_asset(path, only_if_is_dirty=False))

| Asset | .uasset mtime |
|---|---|
| /Game/_Local/AnimTest/RT_AS_RelaxedIdle_R3_v3m (391 keys @30 fps, 342 tracks, 13.0 s) | 2026-11-24 05:13:44 |
| /Game/_Local/Clip/LS_Clip24_v3m (AnimDriver = v3m) | 2026-11-24 05:13:44 |
| /Game/_Local/Clip/LS_Clip24_Blink_v3m (AnimDriver = v3m, Face = AS_H9_FaceClip) | 2026-11-24 05:13:44 |

## Offsets (final = run4; degrees, world axes per key, children follow)

pelvis -3 (thighs keep world rot), spine_01 -3, spine_02 -3, spine_03 +7, spine_04 +9, spine_05 +7 (thoracic total 23),
neck_01 0, neck_02 cancels 0.8 of the accumulated pitch, head back to its v3k world rotation (gaze exact).
Clavicle protraction L 6.5 / R 10, drop 3. Upper arm adduction L 3.5 / R 2.5, extension L 6 / R 7.
Fingers absolute MCP/PIP/DIP: index 30/35/17, middle 35/40/17, ring 40/45/18, little 45/50/18.
Life: finger ±2 (2 cycles/loop, phase L 0 / R 1.7, +0.35 per finger), thumb_02 ±1, wrist ±1.5 (phase L 0 / R 2.1).
Breath 0.5 deg on spine_04/05 with neck_01 counter, 4 cycles in 13 s = 18.5 bpm. All terms loop-safe (integer cycles).
Feet lock: pelvis translation corrects the mean foot delta. Foot z unchanged (7.0 bone); floor stays 4.907.
Runs: run1 (add 12/9, ext 11.5) put the L forearm into the trunk -> rejected. run2 CVA 34.5 -> run4 (neck_02 share 0.8).

## Measures (A15 method; v3k = A15 values)

| Measure | v3k f150 | v3m f150 | v3m f0 / f240 | Target | Flag |
|---|---|---|---|---|---|
| Stature | 154.7 | 154.0 | 153.7 / 153.8 | 152-156 | ok |
| Head height (axis) | 20.4 | 20.6 | 20.8 / 20.7 | - | note |
| Trunk lean | 1.4 | 5.0 | 5.8 / 5.9 | 3-6 | ok |
| CVA | 41.2 | 35.5 | 34.2 / 38.2 | 40-50 | FAIL |
| Surface kyphosis | 7.0 | 10.9 | 12.3 / 12.0 | >= 25 | FAIL |
| Occiput to wall | 12.8-13.7 | 14.0 | 13.8 / 14.2 | 3-8 | FAIL |
| Buttock behind upper back | 4.9 | 3.2 | 3.3 / 3.3 | <= 0 | FAIL |
| Protraction L / R (A15 world x) | 2.0 / -0.4 | 4.5 / 3.0 | 4.7/3.1 ; 4.5/3.5 | 2-5 | ok |
| Protraction L / R (body frame) | 0.4 / 1.1 | 3.1 / 4.6 | 3.4/4.7 ; 3.1/4.9 | 2-5 | ok |
| Abduction L / R (A15) | 14.8 / 15.3 | 12.2 / 12.1 | 13.1/11.9 ; 13.8/11.3 | 6-9 | FAIL |
| Abduction L / R (body frame) | 16.5 / 16.0 | 12.9 / 13.8 | - | 6-9 | FAIL |
| Wrist fwd of hip L / R (A15 world x) | 12.7 / 0.6 | 10.0 / -0.3 | 8.2/-1.0 ; 7.0/-0.6 | 0-5 | L FAIL (yaw artefact) |
| Wrist fwd of hip L / R (body frame) | 7.4 / 6.4 | 5.6 / 4.5 | 3.7/3.8 ; 2.2/3.8 | 0-5 | L EDGE |
| Hand-thigh gap (front ortho) | 0.2-2.8 | 0.2 / 0.2 | 0.2 | 0-2 | ok |
| Elbow L / R | 17.6 / 13.8 | 17.6 / 13.8 | unchanged | 10-20 | ok |
| Knee L / R | 8.7 / 7.0 | 8.7 / 7.0 | 9.9/8.0 ; 9.3/6.6 | 5-10 | ok |
| Index MCP / PIP L | 24.8 / 18.7 static | 29.5 / 34.5 | 30.0/35.0 ; 29.5/34.5 | 30/35 | ok, moves |
| Middle MCP / PIP L | 32.9 / 32.7 static | 35.2 / 40.2 | 35.7/40.7 ; 33.9/38.9 | 35/40 | ok, moves |
| Max width deltoid/sleeve | 42.2 | 40.7 | 40.8 / 41.0 | 37-41 | ok |

Abduction: lower than 12 deg puts the hand and forearm into the trunk/thigh (run1), so the target 6-9 is not safe on this mesh.
Kyphosis/occiput/buttock: the bones flex 23 deg, but the back silhouette (body mesh + cardigan) stays flat. Mesh limit.

## Faults (lit stills)

1. f150 left: grey patch (blouse/body) through the cardigan at the left armpit. Also f0/f240 left. FAIL.
2. f150 right/back: small dark specks on the trousers (back of the right thigh). Also in v3k. FAIL (garment).
3. f150 front: horizontal shade line under the bust on the cardigan. Also in v3k. FAIL (garment).
4. f150 left: small jag in the collar edge near the nape. Minor. Nape itself clean: no fold, no crease.
5. Upper back is rounder in the before/after, but the buttock stays the rearmost point. FAIL vs target.

## Head size

The v3k bake has head bone scale 0.94 on all frames (the only scaled bone). 21.8 x 0.94 = 20.5, which matches the 20.4 measure.
Head scale not changed. The 1.04 comparison still was not made (time box).

## State-changing calls and restores

| Call | Restore | Verified |
|---|---|---|
| Created + saved v3m anim, LS_Clip24_v3m, LS_Clip24_Blink_v3m | none (new assets) | files exist |
| Opened LS_Clip24_v3m, frames 0/150/240/1/151/241 | opened /Game/_Local/AnimTest/LS_V3Proof, frame 150 | yes, v3k |
| Studio_Capture props (A15 method) | p15_restore() from P15_CAP0 | yes: loc (189.17,-24.63,145.40), yaw 172, PERSPECTIVE, ortho 1536, FINAL_COLOR_LDR, flags [], RT2D_3 |
| Face component after sequence change | h9/face_mode.py G_FACE_MODE='leader' | yes: leader SkeletalMeshComponent0 |

End: dirty = M_H4_Cloth, /Temp/Untitled_1 only. Floor 4.907. 7 studio lights untouched. 4 garments visible. CLIP_HANDLE None.

## Clip render recipe for v3m (editor Python, clip14e.py)

1. `G_FACE_MODE='anim'`; exec `_local/characters/scripts/v3_scratch/p15/face_mode_v3m.py` (opens LS_Clip24_Blink_v3m).
2. `G_MAKE_SEQ=False; G_RUN=<name>; G_OUTD=<out dir>; G_FRAMES=312; G_TICKS=3; G_WARM=16; G_RESTORE=True`; exec `e14/clip14e.py`.
3. After it: `G_FACE_MODE='leader'`; exec `h9/face_mode.py`.

## Files

Stills `_local/characters/clips/p15_pose/`: a_f{0,150,240}_{front,left,right,back,q3p}.png, m_a_f*_*.png, f*.json,
p15_measures.json, p15_contact.png, p15_before_after_left.png.
Scripts `_local/characters/scripts/v3_scratch/p15/`: fk.py, hier.py, gen_m.py, bodyf.py, bake_v3m.py, seq_v3m.py, p15.py,
meas_v3m.py, face_mode_v3m.py. Keys: `v3_scratch/data/p15/keys_v3m.{npy,json}`, logs gen_m_run3/4.txt.
