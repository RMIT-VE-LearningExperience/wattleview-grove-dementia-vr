# G20 blouse v19 (collar repair) - 2026-11-24 - result: FAIL

## Pose proof (true editor pose, numpy LBS, skin = C4i Q inv(R) C4)
- LBS vs Blender evaluated mesh: 2e-5 cm (blouse, body). Face: leader mode, FACIAL_* bones follow body ancestor.
- PARTIAL: collar shape, wide opening, ragged right inner edge, jagged left wing match the editor frame f240.
- Chest-skin patch in the V does not reproduce: in Blender the face mesh covers the V.

## Method
- Rest remap of angle around the neck_01 axis: collar front edges 8.3/9.2 deg -> 0.4 deg (closes the neckline).
- Height limit ZLIM = neck_01 - 6.3 cm (rest z 1.155 m, 121.0 cm above sole); full move at neck_01 - 3.5 cm.
- Then 8 push-out passes in posed state (rest, f0, f150, f240) vs face + body, clearance 0.35 cm, mapped to rest by inverse LBS.
- Move max 2.58 cm; below ZLIM max 5e-7 cm. Weights, order, polys, slots, groups, UVs, bones unchanged (FBX check all equal).

## Numbers v16 -> v19 (collar = rest z > ZLIM)
| pose | collar pokes skin | min clear cm | card_in_blouse | collar_in_card |
| rest | 114 -> 0  | -1.94 -> +0.15 | 506 -> 793 UP  | 192 -> 183 |
| f0   | 1465 -> 19 | -1.69 -> -0.59 | 757 -> 1020 UP | 192 -> 217 UP |
| f150 | 1549 -> 20 | -1.71 -> -0.61 | 721 -> 875 UP  | 222 -> 210 |
| f240 | 1514 -> 19 | -1.80 -> -0.60 | 718 -> 1039 UP | 175 -> 202 UP |

## Look
- f150_front, f0_q3: neckline now closed, collar symmetric. BUT new blouse shards poke through the cardigan
  at both upper chest sides (front remap of the blouse body near |th| 25-45 deg). FAIL.
- f240_close: new flap on stand (her right), floating fragment near right wing tip, bumpy left wing top edge. FAIL.
- f150_q3, back: not viewed (time box).

## Next try (not done)
- Do not remap the blouse body island; remap the collar island only, and keep the body front under the cardigan at 0.
- Add cardigan-vs-blouse to the push loop (push blouse inward), and smooth the collar stand after the push.

## Files
- export/garments/v19b/MariaElder_Blouse_v19.fbx, v19b_work.blend
- clips/g20_garments/g20_*.png ; scripts/v3_scratch/g20/ (g20lib, g20_build, g20_measure, g20_render, g20_fbxcheck)
