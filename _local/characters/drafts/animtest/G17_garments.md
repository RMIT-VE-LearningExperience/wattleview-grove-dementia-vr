# G17 garments: cardigan v17 front repair (2026-11-24)

## Files
- export/garments/v17/MariaElder_Cardigan_v17.fbx, export/garments/v17/v17_work.blend
- clips/g17_garments/g17_cmp_{front,q3,left,right,front_rake,back}.png (v16 left, v17 right, pose v3n, 1000 px panels)
- clips/g17_garments/g17_flexm4_q3.png, g17_flexp4_q3.png (v17 only, q3 + left)
- scripts/v3_scratch/g17/: g17_build.py, g17_render.py, g17_measure.py, g17_fbxcheck.py, build_log.json, measure.json

## Cause
- Underbust crease: v14 has it too in pose v3n. Skinning fold-over from the spine flexion at the underbust.
- Box plateau and hem ledge: new in v16. The G15/G16 front_target (row/column upper hull + monotone drop)
  with hard blend edges at |x| 11-14 cm and at h 84-87 / 113.5-117 cm.

## Method (g17_build.py, method B)
- Start from v16_work.blend. Build exact per-vertex LBS matrices for v3n (check vs evaluated mesh: 0.0 cm).
- Front mask: angle around the trunk < 68 deg full, blend to 0 at 96 deg; h > 70 cm; top blend 112-121 cm;
  arm weight (upperarm/lowerarm/hand) 0.02-0.15 blend out. Hem rib held fixed. 4200 verts.
- Posed Taubin smooth (lambda 0.6, mu -0.62), 220 iterations + 20 Laplacian passes, panel verts only.
  Placket and buttons carried by diffused displacement; each button island gets one rigid shift.
- Per-vertex inward limit: room to blouse/body along -normal (ray cast) minus 0.45 cm. No nearest-point push
  (a push gave spikes in an earlier run).
- Inverse LBS back to rest. All faces smooth, no custom split normals, 0 sharp / flat / zero-area faces.

## Moves (rest, v17 vs v16)
- max 1.76 cm, mean 0.31 cm over the 4200 mask verts, 2969 verts > 1 mm.
- Outside the mask: 0.0 cm. Back (y > 0, 9635 verts): 0.0 cm. Sleeves (arm weight > 0.15, 8008 verts): 0.0 cm.

## Clearance / pokes, front core (h 86-114, |x| < 16 cm), v16 -> v17
| pose | body poke | body min cm | blouse poke | self-cross tris (front) |
|---|---|---|---|---|
| rest | 0 -> 0 | 0.56 -> 0.41 | 211 -> 242 | 509 -> 77 |
| v3n | 57 -> 55 | -1.76 -> -1.64 | 238 -> 283 | 1010 -> 58 |
| v3n flex -4 | 61 -> 56 | -1.80 -> -1.67 | 296 -> 338 | - |
| v3n flex +4 | 57 -> 57 | -1.73 -> -1.60 | 263 -> 340 | - |
- Body and blouse "pokes" sit at h 99-107 in both versions: the V-neck placket edge and its inner face.
  They are not visible in the renders. The blouse count rises by about 45-75; not visible either.
- Self-crossing in the front region falls from 1010 to 58 triangle pairs at v3n.

## Result
- Plateau: gone. Hem ledge: softer, the lip at the top of the hem rib stays (rib held fixed).
- Crease: a soft fold remains at v3n near the placket; at flex +4 it comes back clearly (skinning fold).
- Bust: smoother and lower shade line, still reads as two masses.

## FBX check (v17 vs v16 re-import)
- verts 25000, polys 25076, polyverts, slots, groups, UV, UV sum, 341 bones: all same.
- mesh scale 1, armature scale 0.01. Export with v8common.export_fbx (G16 settings).

## Import notes
- Same as v16: e14/imp14.py with SRC_DIR = export/garments/v17, skeleton SKM_R3N_Body_SeamFixW,
  scale 1.0, convert_scene True. Re-assign the MIs after import. No Unreal step was done in G17.

## v18 (second pass, 2026-11-24)
- Files: export/garments/v18/MariaElder_Cardigan_v18.fbx, v18_work.blend. Script: scripts/v3_scratch/g17/g18_build.py (+ g18_measure.py, g18_fbxcheck.py).
- Weights: harmonic diffusion (6000 Jacobi steps) of all groups on the v17 front mask (6586 verts), falloff to zero at the side seams, taper 86-91 cm to the hem rib. Prune to 4 influences, sum 1. Button verts copy the weights of the nearest placket vert.
- Weight gradient |dw|/cm on the front panel (max / p99 / p95): v17 0.77 / 0.33 / 0.17, v18 0.65 / 0.23 / 0.15. Target 0.12 NOT met; max sits at the placket foot (h 85) and at x 11-12 cm, h 103.
- Weight change outside the mask: 0.0. Groups and bones unchanged. FBX vs v16: counts, slots, groups, UVs, bones, scales same; weights differ on 5925 verts, all inside the v18 front mask (0 outside).
- Bridge: outward-only membrane in pose space at v3n (700 Laplacian passes, inward limit 0.15 cm along the outward normal), off near the placket (0.8-2.5 cm), off above h 108, taper to zero at the rib top (88.5-94 cm). Placket and buttons carried by diffusion. Posed move max 2.09 cm, mean 0.68 cm. Inverse LBS with the new weights: posed check 0.0 cm.
- Bug found and fixed in this pass: the evaluated normals pointed half inward; the first membrane pushed the bust 1.7 cm into the body (780 new pokes). Normals are now flipped to face -y.
- Back, sleeves, shoulders, collar: 0.0 cm move. Rest move max 5.2 cm (front only, from the new weights).
- Body core pokes v17 -> v18: test2 55 -> 49, -4 56 -> 54, +4 57 -> 50, +8 54 -> 49 (min -1.57 -> -1.94 cm at +8). Rest 0 -> 1.
- Blouse core pokes v17 -> v18: test2 375 -> 451, -4 438 -> 510, +4 473 -> 573, +8 400 -> 606 (V-neck area, h 102-107).
- Look: the wide underbust fold of v17 is gone at v3n (rake sheet). A short pinch stays beside the placket under the bust at -4, +4 and +8. Side view: the hollow between bust and belly is softer but still there. Hem lip at the rib top: same as v17.
- Sheets: clips/g17_garments/g18_cmp_{q3,front,left,right,front_rake,back}.png, g18_flex_q3.png.

## v19 (G19, 2026-11-24) - FAIL (crease remains)
- Pose proof: YES. Blender rig driven by the true UE pose JSON (skin = C^-1 Q R^-1 C, pose err 2e-6). Posed v17 shows the editor crease; posed v18 shows the editor blouse patches. Sheet: clips/g19_garments/g19_proof_pose.png.
- Method: per true pose f0/f150/f240, outward-only membrane on posed v17 front (|x|<9-12.5 cm taper, h taper), clearance push to blouse v16/body (only where the surface normal agrees), placket carry, rigid buttons; weighted inverse LBS (f150 x2) with the UNCHANGED v17 weights; 10-pass rest displacement smooth; local damping where a new rest self-cross appeared.
- Weights/verts/polys/slots/groups/UVs/bones: identical to v16 (fbxcheck n_changed 0). Back and sleeves move 0.0. Max rest move 1.52 cm.
- Counts (front mask; body poke / blouse poke / selfx), v17 -> v19:
  rest 0/349/3628 -> 0/297/3628; f0 207/491/5584 -> 207/412/5337; f150 235/443/5532 -> 235/362/5263; f240 150/400/5576 -> 150/317/5319. Body min clearance core 0.41 -> 0.50 cm.
- Blouse "pokes" are mostly mis-signed reads (blouse v16 has ~12% flipped front normals); core blouse min clearance target 0.3 cm is NOT proven.
- Visual: the crease under the bust is still there at f0/f150/f240 (at f240 it reads darker). Profile probe: the membrane target moves the crease rows by only 0.0-0.1 cm; the crease is a sharp fold line, not a valley that an outward Laplacian fills.
- Next idea: rebuild the under-bust band as a new surface (loft/fit from the bust apex row to the belly row per column in posed f150 space), not a smoothing of the existing fold.

## v20 (G21, 2026-11-24) - FAIL, not exported
- Method: from v17, per-column cubic Hermite (smoothstep) band in true f150 posed space, from the bust apex row (h 104-116) to the belly max row (h 88-101). Parametrised by rest H0 per column. Side taper 10-16 cm, buttons rigid. Clearance by axis sign (closest point, sign = horizontal outward from the body core axis). Inverse LBS with weights f150 3, f0 1, f240 1.
- Cause found (probe5): on the LEFT front (x -3..-12 cm) the posed v17 cloth folds OVER itself at the crease. Two cloth layers (rest H0 ~99-101 and ~105-106) share the same posed (x, h) and depth 11.6-13.1 cm. The right side (x +4) has one layer.
- Result, last run: 1646 new posed self-crossing pairs at f150 from the Hermite targets (2373 after the clearance push); 3125 new rest crossings needed damping. One inverse-LBS rest shape cannot meet f0/f150/f240: residual p99 3.1-3.7 cm. Target moves max 3.3-4.0 cm.
- Earlier runs: y-only Hermite 1678 new posed crossings; rest-H0 parametrisation 1257. No run reached 0.
- No FBX, no renders, no profile/poke table: the gate fails on the self-crossing count before render. v20_work.blend in export/garments/v20/ is evidence only. Do not import.
- Next idea: un-fold first. Re-order the two left layers in rest space (move the H0 105-106 layer up and out over the H0 99-101 layer), or re-drape the front panel below the bust (cloth sim / shrinkwrap to a lofted target in REST space with a per-pose corrective), not a posed-space height field.

## v21 (G22, 2026-11-24) - FAIL (gate), but the method opens the fold; not exported
- Method: per vertex, REST column (rest x, 0.5 cm bins, topological front side by BFS) and t = rest height between belly row Hb (~88) and apex row Ha (~110) of that column. Posed f150 target = 3D cubic Hermite between the posed belly-row and apex-row points, tangents from the posed cloth below/above; vertices placed by rest arc fraction (even compression). Placket and buttons frozen; panel taper 0.5-3.5 cm from the placket, 10-16 cm to the side. Core-axis clearance push, light smooth of displacement, exact f150 inverse (residual 0.0001 cm).
- Band compression: new curve is 6.8 % shorter (mean; 1-23 %) than the folded posed cloth path.
- Fail-fast: band self-crossing pairs at f150 352 (v17) -> 65 (v21). Front-mask selfx: f0 5584->5471, f150 5532->5422, f240 5576->5464; rest 3628->3776 (151 NEW at rest).
- Pokes (axis sign, all front/core/min core cm): body f150 200/0/0.41 -> 124/0/0.74; blouse f150 81/68/-0.38 -> 28/22/-0.17. Same trend at f0/f240.
- Profile max |2nd diff| cm (x -9,-7,-3,3,5,7,9) f150: 0.77,0.48,0.57,0.69,1.08,0.63,0.26 -> 0.16,0.41,0.57,0.20,0.15,0.11,0.09 (x -5 hits the button edge: 29.7 both).
- Visible faults (g22_cmp_q3l, g22_rake_front): crease line mostly gone and the left side profile is smooth, BUT lumpy broken bulges at both side seams; short puckers next to the placket at the old crease rows (taper zone); a soft vertical hollow under the right bust.
- Max move 3.59 cm; back 0.0; outside front mask 0.0; front verts with arm/clavicle weight move up to 2.9 cm.
- Next: narrow the side taper (7-12 cm) and check the side push; widen the placket taper; damp the 151 rest crossings. v21_work.blend is evidence only.
