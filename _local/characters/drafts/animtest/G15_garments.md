# G15 garments v15 (blouse, cardigan, trousers) - log

Blender 4.5.16 headless only. Rest-pose vertex moves only. Topology, UVs, slots, weights, bone names and vertex counts are unchanged (FBX re-import check: verts, polys, slots, groups, UV, bones all equal to v14/v13; mesh scale 1, armature 0.01).

## Outputs
- FBX: `_local/characters/export/garments/v15/MariaElder_{Blouse,Cardigan,Trousers}_v15.fbx` + `v15_work.blend`
- Proofs: `_local/characters/clips/g15_garments/` (before_* / after_*, `g15_before_after.png`, `g15_cmp_*.png`, `g15_slice_backline_rest.png`, `g15_slice_backline_test.png`, `g15_slice_front_rest.png`)
- Scripts + numbers: `_local/characters/scripts/v3_scratch/g15/` (g15lib, g15_build, g15_measure, g15_render, g15_fbxcheck, g15_compose, before.json, after.json, fbxcheck.json)

## Old against new (cm)
| Item | Target | v14/v13 | v15 | Result |
|---|---|---|---|---|
| Cardigan apex inward step to h88 | <=0.8 | 1.54 / 1.46 | 0.02 / 0.02 | PASS |
| Cardigan bust/underbust (side silhouette) | <=1.5 | 0.64 | 0.43 | PASS |
| Blouse bust/underbust (apex columns) | <=2.5 | 2.97 / 2.98 | 2.98 / 2.62 | FAIL |
| Blouse side silhouette step | <=2.5 | 3.53 | 3.60 | FAIL |
| Cardigan sleeve girth t0.65 (radius delta) | -1.2..-1.5 | 31.4 | 27.2 (-0.68) | FAIL, body floor |
| Sleeve width z107, hanging pose | -2.5..-3 | 39.7 | 37.7 (-2.0) | PARTIAL |
| Trouser hip (body 100.0) | +6..+8 | 103.9 | 107.3 | PASS |
| Trouser abdomen (body 96.3) | +4..+5 | 99.8 | 100.7 | PASS |
| Trouser waist | as is | 92.3 | 92.3 | PASS |
| Mid thigh | ~62 | 56.2 | 60.4 | close |
| Knee | ~50 | 44.8 | 49.8 | PASS |
| Calf | ~47 | 45.2 | 47.1 | PASS |
| Hem (+2) | ~45 | 40.1 | 45.3 | PASS |
| Hem height | same | 6.0 | 6.0 | PASS |
| Leg gap test pose, min | no cross | 1.96 | 1.0 (h52) | PASS |
| Trouser poke test pose | - | -0.74, 146 v | -1.29, 168 v | WORSE |
| Cardigan vs blouse neg, test pose | - | 740 | 556 | better |

### Back line at the spine (|x|<1 cm, rearmost y, rear +)
| h | v14 rest | v15 rest | v14 test | v15 test |
|---|---|---|---|---|
| 101 | 9.89 | 12.74 | - | 12.27 |
| 109 | 10.12 | 12.42 | 8.21 (108) | 10.36 |
| 113 | 10.08 | 12.32 | 7.10 (112) | 9.26 |
| 117 | 9.92 | 12.04 | 5.96 (116) | 7.89 |
| 121 | 9.51 | 10.36 | - | - |
| 125 | 9.19 | 9.29 | - | - |
Dome +2.2 cm at h114-120. The back-fall fill adds up to 3.0 cm in the waist hollow, so v15 is +2.3 to +2.9 at h101-113 (more than the dome alone). Hem unchanged 13.19-13.54 (h81-83): no extra flare.

## Method
1. Front: raycast front map; target = row upper hull, per-column drape from apex down to h84, concave hull apex to z117; forward only, clip 2.5, Gaussian sigma 2; weights zone x |x| taper x front x surface layer; collar, rib and buttons excluded.
2. Sleeve: radial take-in 1.35 cm about the upperarm axis, floor body+0.5 cm; cap Laplacian (|x|>13, h<124, <=6 mm).
3. Back: dome 2.2 x smoothstep z (102-114 up, 120-128 down) x cosine |x| to 15 cm; then per-column concave hull h82-118 (0-3 cm).
4. Trousers: radial seat ease, rear drape, per-leg ellipse girth targets with straight centre line, blend out h61-67.5, Laplacian 12 passes h52-76, 0.6 behind knee, clearance push 0.3 cm.
Test pose: arms 8 deg, elbows 15, knees 8, upper spine 20 deg (not the 23 deg bake).

## Faults seen (all FAIL)
1. Cardigan back: a vertical edge at the side of the back (|x| ~13-16 cm) in the rest torso-left view. The back-fall weight ends too sharply. The dome is not a broad dome with no edge.
2. Cardigan upper back: a faint horizontal ridge across the shoulder blades in rest_back and test_back.
3. Cardigan, test pose: horizontal crease under the bust (also in v14; weights).
4. Small dark dent on the left shoulder cap (cap Laplacian).
5. Trousers: soft bulge at the upper thigh front/side (hip blend h62-67); vertical folds below the buttock; uneven back-knee/calf shape on one leg (legs_back).
6. Trousers poke-through in the test pose is worse (min -1.29 cm).
7. Blouse front targets not met (see table). Blouse rest clearance min -5.0 at the neck zone (as v14).
8. Stray files: 28 PNGs in `C:\_local\characters\clips\g15_garments\` (first render with a relative path). Cleanup was refused; not retried. The user can delete `C:\_local`.

## Import notes
- Use e14/imp14.py with SRC_DIR = `_local/characters/export/garments/v15`, dest `/Game/_Local/Garments/v15/SKM_Maria_<Kind>_v15`.
- Skeleton SKM_R3N_Body_SeamFixW, uniform scale 1.0, convert_scene True, force_front_x_axis False, no materials.
- Re-assign MIs after import: blouse MI_H10_Blouse_C1 x2 + MI_H6_BlouseButton; cardigan MI_H5_Cardigan / CardiganRib / Button; trousers the v13 MIs.
