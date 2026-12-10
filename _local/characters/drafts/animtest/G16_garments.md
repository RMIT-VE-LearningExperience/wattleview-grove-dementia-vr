# G16 — garment repair v15 -> v16 (Blender only)

Date 2026-11-24. Base: garments/v14/v14_final.blend + v15 shapes. Script: scripts/v3_scratch/g16/g16_build.py (defaults = final).
Test pose 2 = P16 v3n final offsets (g16lib.set_named_pose 'test2'). No editor call. No commit.

## What changed
- Cardigan back: one smooth field nape to hem, side seam to side seam, peak T4-T7, dome 1.5 cm (back verts 7029). Ridge band gone.
- Cardigan over blouse: push only on verts that G16 moved (h 84-126), floor -0.6 cm, then Laplacian smoothing.
- Armpit weights (cardigan): body-weight transfer in a 10 cm zone, 10 passes (1298 verts, max weight change 0.17). Same verts, order, slots, groups, UVs.
- Blouse: posed armpit solve (test pose 2, left side), converged -0.44 -> +0.16 cm; max move 1.8 cm. Blouse v16 exported.
- Trousers: leg radius field smoothed along height (sigma 12 cm), ellipse blend 60-72 cm, move clamp -2.5/+5 cm. Twist folds and front thigh bulge gone.

## Measures v15 -> v16 (rest, cm)
| Measure | v15 | v16 |
|---|---|---|
| Trousers mid-thigh / knee / calf / hem+2 girth | 60.4 / 49.8 / 47.1 / 45.3 | 59.7 / 49.5 / 48.8 / 43.6 |
| Trousers hip / abdomen / waist | 107.3 / 100.7 / 92.3 | same |
| Cardigan bust over underbust L/R/mid | 0.02 / 0.02 / 0.39 | same |
| Cardigan valley max | 29.38 | 28.71 |
| Back roughness p50 / p99 / max (mm) | 0.47 / 3.17 / 6.74 | 0.34 / 3.09 / 5.80 |
| Test pose width z107 garments | 37.7 | 37.8 |

## Pokes and min clearance (trunk_legs; arm_hand in brackets), v15 -> v16
| Pose | Blouse | Cardigan | Trousers |
|---|---|---|---|
| rest | 0, 0.15 -> 0, 0.10 | 3, -2.86 -> 3, -2.86 (116 -> 115 @ -0.25) | 0, 0.25 -> 0, 0.25 |
| test | 353 -> 353 (28 -> 4) | 611 -> 634 (745 -> 746) | 0, 0.25 -> 0, 0.25 (168 -> 173 hand) |
| test2 | 171 -> 171 (22 -> 0) | 314 -> 334 (764 -> 770) | 0, 0.21 -> 0, 0.21 (176 -> 175 hand) |
Notes: the 3 rest cardigan pokes and the blouse posed trunk counts are the same in v15 and v16 (open-edge / skinning artifacts).
Trousers arm_hand pokes = the hand in contact with the hip side, not a garment fault. Trousers target 0.3 cm: not met (0.21-0.25).
Card over blouse, posed neg count: test 507 -> 669, test2 628 -> 650 (open-mesh sign noise; no visible poke in renders).

## Armpit zone, test pose 2 (8 cm ball at the armpit point), min / p5 / n<0.8 cm of n
| Garment | Left | Right |
|---|---|---|
| Blouse | v15 -0.44 / -0.29 / 31 of 33 -> v16 +0.09 / 0.38 / 4 of 18 | no blouse verts in zone (v14 too) |
| Cardigan | v15 -0.67 / -0.22 / 67 of 138 -> v16 -0.67 / -0.22 / 49 of 148 | v15 -1.14 / -0.22 / 50 -> v16 -1.03 / -0.03 / 23 of 190 |
The 0.8 cm target is not possible by garment shape: in test pose 2 the body's own arm-trunk skin gap is 0.01-0.22 cm
(h 88-110 cm). A cardigan solve for 0.8 cm diverged. Fix: more arm abduction in v3n (gap of about 3 cm), or accept it.

## Checks
- fbxcheck (g16_fbxcheck.py, fbxcheck.json): verts, polys, slots, groups, UVs, bones (341) the same as v15. Mesh scale 1, armature 0.01.
- Export settings: v8common export_fbx as G15. No new bones.

## Files
- export/garments/v16/: MariaElder_{Cardigan,Trousers,Blouse}_v16.fbx, v16_work.blend.
- clips/g16_garments/: g16_cmp_* (8 sheets + rest_back), g16_armpit_L/R.png, v15_* and v16_* source renders.

## Import (as G15)
e14/imp14.py with SRC_DIR = export/garments/v16, dest /Game/_Local/Garments/v16/SKM_Maria_<Kind>_v16,
skeleton SKM_R3N_Body_SeamFixW, scale 1.0, convert_scene True. Re-assign the MIs after import.
