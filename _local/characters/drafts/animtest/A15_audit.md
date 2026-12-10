# A15 — Maria posture and proportion audit (clip v4 pose, all garments)

Date: 2026-11-24. Audit only. No fix, no asset save. Editor: UE 5.7.4, /Temp/Untitled_1.
Pose path: /Game/_Local/Clip/LS_Clip24 (24 fps, RT_AS_RelaxedIdle_R3_v3k), frames 0 / 150 / 240.
Limits: `_local/characters/targets/anthropometry_female_80plus.md`. "ESTIMATE, own" = my limit, not from that file.
Head height H = 20.4 cm (head axis). Frame f150 unless stated.

## Table

| # | Measure | f150 | f0 / f240 (if >10 % diff) | Limit | Flag |
|---|---|---|---|---|---|
| 1 | Stature (no groom, vertex to floor 4.907) | 154.7 | 154.5 | 150-160 | ok |
| 2 | Head height (head axis) | 20.4 | 20.6 | 20.5-22 | EDGE |
| 3 | Heads tall | 7.58 | 7.51 | 7.0-7.4 | OUT |
| 4 | Trunk lean (deg) | 1.4 | 2.2 / 2.3 | 2-8 | EDGE |
| 5 | CVA (deg; head yaw ~23 deg) | 41.2 | 39.9 / 45.0 | 36-46 | ok |
| 6 | Surface kyphosis (deg), config a | 7.0 | 8.6 / 7.6 | 40-55 | OUT |
| 6b | Surface kyphosis, config b (no cardigan) | 1.8 | - | 40-55 | OUT |
| 7 | Occiput to wall (cm) | 12.8-13.7 | - | 3-8 | OUT |
| 8 | Buttock behind upper back (cm) | 4.9 | - | (flat back sign) | OUT |
| 9 | Protraction, upperarm minus thigh x (cm) L / R | 2.0 / -0.4 | - | 2-5 | EDGE / OUT |
| 10 | Arm abduction, front (deg) L / R | 14.8 / 15.3 | - | 5-15 | EDGE |
| 11 | Wrist in front of hip line (cm) L / R | 12.7 / 0.6 | 11.0 / 9.9 (L) | 0-5 ESTIMATE, own | OUT / ok |
| 12 | Hand to thigh gap, front ortho (cm) | 0.2-2.8 | - | 0-3 ESTIMATE, own | ok |
| 13 | Elbow flexion (deg) L / R | 17.6 / 13.8 | - | 10-25 | ok |
| 14 | Knee flexion (deg) L / R | 8.7 / 7.0 | - | 3-10 | ok / EDGE |
| 15 | Finger curl MCP / PIP index (deg) | 24.8 / 18.7 | same at f0, f240 | moves | static |
| 16 | Finger curl MCP / PIP middle (deg) | 32.9 / 32.7 | same | - | static |
| 17 | Upper arm joint to joint (cm) | 24.06 | - | 32-38 (acromion-olecranon) | OUT (short) |
| 18 | Forearm (cm) | 21.83 | - | 21.5-23.5 | ok |
| 19 | Hand length estimate (cm) | 17.4 | - | 16.5-18.5 | ok |
| 20 | Hand breadth MCP, skin estimate (cm) | ~7.1 | - | 7-8 | ok / EDGE low |
| 21 | Shoulder joint-centre breadth (cm) | 26.3 | - | 28-32 ESTIMATE, own | OUT low |
| 22 | Shoulder top width (GH+4 cm) | 33.8 | - | 34-37 | EDGE |
| 23 | Max width at deltoid/sleeve, config a (cm) | 42.2 (z 107) | - | 37-41 | OUT |
| 23b | Max width / H | 2.07 | - | 1.9-2.0 | OUT |
| 23c | Max width, config b | 39.0 | - | 37-41 | ok |
| 24 | Sleeve mid upper arm L / R, a vs b (cm) | 10.6 / 9.9 vs 7.6 / 6.9 | - | cardigan adds ~3 | note |
| 25 | Bust point height (cm) / stature ratio | 107.2 / 0.69 | - | 99-103 / 0.64-0.67 ESTIMATE, own | OUT high |
| 26 | Bust over underbust, a / b (cm) | 3.5 / 5.8 | - | low, soft | note: pointed |
| 27 | Bust over abdomen (cm) | -1.3 | - | - | note |
| 28 | Chest depth at bust (cm) | 31.7 | - | - | note |
| 29 | Abdomen depth max (cm) | 36.7 | - | - | n/m: hand in side mask |
| 30 | Waist width a / b (cm) | 41.5 (z 81.6) / 34.8 (z 100) | - | - | n/m in a: arms merge |
| 31 | Hip width a / b (cm) | 48.7 / 41.8 | - | - | a includes hands |
| 32 | Thigh mid width, one leg (cm) | 17.5 (body ~14.9) | - | ease 4-6 ESTIMATE, own | OUT: ease ~2.6 |
| 33 | Knee / calf / hem z12 width (cm) | 14.2 / 14.3 / 12.7 | - | - | straight narrow leg |
| 34 | Crotch height, clothed (cm) | 62.3 | - | 67-71 | low: legs NOT long |
| 35 | Neck width 2.5 cm under chin (cm) | 9.8 | 18.2 / 12.0 | - | unstable (collar) |
| 36 | Stance, ankle centres (cm) / foot yaw L, R | 20.1 / 15, 31 | - | - | note |
| 37 | Pelvis / shoulder yaw to her right (deg) | 22.8 / 21.5 | - | - | note |

## Causes (fault, verdict, cause, fix proposal)

1. Arms off body, stiff fingers: PARTLY CONFIRMED. L wrist 12.7 cm in front of hip line (OUT). Abduction 15 deg (EDGE). The front ortho gap is only 0-2.8 cm, so the 10 cm gap comes from the 22 deg body yaw in the shot lens. The fingers have no animation (static over all frames). Cause: pose/animation + camera angle. Fix: bring L hand back 8 cm, abduction to 8 deg, add finger curl and motion.
2. Upright chest, square shoulders: CONFIRMED. Kyphosis 7 deg (target 40-55), occiput to wall 13 cm, buttock is the rearmost point, lean 1.4 deg, R protraction -0.4. CVA 41 is in band. Cause: body mesh (flat upper back) + pose. Fix: add thoracic flexion on spine_03/05 (+15-20 deg) and clavicle protraction.
3. Bust high and pointed: CONFIRMED. Bust point 107 cm = 0.69 stature, projection 3.5 (5.8 under the blouse). Cause: body mesh; the garments follow it. Fix: lower the bust 5-7 cm and soften it on the body mesh.
4. Padded shoulders and upper arms: CONFIRMED for width. 42.2 cm = 2.07 H (OUT); 39.0 without the cardigan (ok). Sleeve adds ~3 cm. Cause: garment (cardigan sleeve and shoulder volume). The bone upper arm is also short (24 cm). Fix: take in the cardigan sleeve 2-3 cm.
5. Leggings, slim long young legs: PARTLY CONFIRMED. Thigh ease ~2.6 cm, straight narrow leg (garment). Long legs REFUTED: crotch 62 cm is under 67. Abdomen and hip: n/m (hands merge in the masks). 7.58 heads tall adds to the young look. Cause: garment cut + head/body ratio. Fix: add 3-4 cm ease and a soft taper to the trousers.
6. Large smooth young hands: NOT CONFIRMED by size (length 17.4, breadth ~7.1 in band). Smooth/young skin: n/m (texture and light, not measured). Fix: check the hand skin texture and the light at close range.

## Methods (short)

- Ortho captures: ortho width 320 cm (0.16667 cm/px), camera centre z 88, dist 400 (back views dist 250: wall at x -300).
- Masks: show-only list (Body, Face, garments; no grooms, no panels), SCS_BASE_COLOR, unlit flags off, threshold max channel >= 2.
- Config b: cardigan left out of the show-only list (no visibility change on the actor).
- Bones: R3N Body and Face sockets. Kyphosis: back line tangents at C7 and T12 (+/-3 cm). C7 = back silhouette at neck_01 z.
- Scripts: `_local/characters/scripts/v3_scratch/a15/a15.py` (editor), `a15_meas.py` (outside the editor, PIL/numpy).

## Files (`_local/characters/clips/a15_audit/`)

- `a15_contact.png` — f150 config a: front, left, right, back, 3/4 perspective (shot-1 lens).
- Config a lit: `a_f{0,150,240}_{front,left,right,back,q3o,q3p}.png` (q3o = 3/4 ortho, q3p = 3/4 perspective hfov 30).
- Config b lit: `b_f150_{front,left,back}.png`.
- Masks: `m_a_f{0,240}_{front,left}.png`, `m_a_f150_{front,left,right,back}.png`, `m_b_f150_{front,left,back}.png`.
- Data: `f0.json`, `f150.json`, `f240.json` (camera meta + bones), `a15_measures.json`.
- A stray `test.json` from the first test was deleted.

## State-changing editor calls and restores

| Call | Restore | Verified |
|---|---|---|
| Studio_Capture props (projection, ortho width, show-only list, show flags, capture source, location/rotation) | `a15_restore_cap()` from A15_CAP0 | yes: loc (189.17,-24.63,145.40), yaw 172, fov 19, PERSPECTIVE, ortho 1536, PRM_RENDER_SCENE_PRIMITIVES, FINAL_COLOR_LDR, TextureRenderTarget2D_3, flags [], auto ortho True |
| Opened LS_Clip24, set frames 150, 0, 240 | Opened LS_V3Proof, set_current_time(150), refresh | yes: LS_V3Proof at 150, v3k, CLIP_HANDLE None |
| Face component state after sequence change | h9/face_mode.py, G_FACE_MODE='leader' | yes: ANIMATION_BLUEPRINT, leader SkeletalMeshComponent0 |

- v3.use_seq not used (it saves LS_V3Proof). No asset saved. No map save, no PIE, no MRQ, no TextureExporterPNG.
- Dirty packages at end: M_H4_Cloth and /Temp/Untitled_1 only (both dirty before the audit). No new dirty package.
- Refused calls: none. Crash: no (crash count stays 1 of 3).
