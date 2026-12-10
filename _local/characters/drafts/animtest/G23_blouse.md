# G23 blouse v20 (collar repair from v16) - 2026-11-24 - result: FAIL (no FBX exported)

## Method (scripts/v3_scratch/g23/: g23lib, g23_build, g23_measure, g23_render, g23_export + g23_fbxcheck unused)
- Island = connected component of M_collar (7912 verts, fully separate from the blouse body -> no blend ring needed).
- Angle remap about the neck_01 vertical axis on the collar island ONLY, weight 1 (front edges 8.3/9.2 deg -> 0.4 deg).
- Push pass in true pose (rest, f0, f150, f240) vs face (neck) + body, signed distance from the skin normals
  (not blouse normals), clearance 0.4 cm, inverse LBS to rest. Correction field smoothed spatially over the island
  (rest kd-tree, Gaussian, radius RAD, same island only), 14 iterations, x1.6 overshoot.
- Try 1: RAD 1.2 cm, collar only. Try 2 (current npy/renders): RAD 2.0 cm + placket top (45 verts above neck_01-5 cm)
  raised 1.5 cm and re-projected on the skin.
- Non-island verts: max move 0.0 cm (exact). No weight / UV / topology change.

## Numbers v16 -> v20 (try 2; try 1 in brackets)
| pose | collar pokes neck | collar pokes body | card_in_blouse | collar_in_card |
| rest | 114 -> 22 (0) | 0 -> 0 | 506 -> 694 (633) UP | 192 -> 90 |
| f0   | 1438 -> 16 (0) | 164 -> 0 | 757 -> 901 (846) UP | 192 -> 115 |
| f150 | 1520 -> 19 (0) | 174 -> 0 | 721 -> 887 (901) UP | 222 -> 107 |
| f240 | 1488 -> 19 (0) | 164 -> 0 | 718 -> 782 (857) UP | 175 -> 113 |
- Try 2 neck pokes come from the raised placket top. Edge ratio max 3.28 in try 2 (placket stretch); try 1 min 0.26.
- card_in_blouse (G20 metric, uses blouse normals) goes UP in both tries -> FAIL by the brief rule.
  But no blouse shard through the cardigan is visible in f150_front/q3 (unlike v19). The metric is probably
  confused by the collar wings that lie on the cardigan; a next pass needs a metric with cardigan normals
  restricted to blouse verts that the cardigan covers.

## Look (try 2)
- f240_close / collar_macro: neckline closed and symmetric, neck no longer cuts the collar; the slit on her left wing
  (try 1) is gone with RAD 2 cm. STILL WRONG: a skin V shows under the collar closure above the top button
  (placket raise too small / it shows white fragments); her right inner stand is still crumpled (as v16).
- f150_q3: clearly better than v16 (closed, clean wings, no shards); small skin triangle remains under the closure.
- back: stand top edge now stands up and is lumpy at the back -> worse than v16.
- f240_close_q3, f150_front, f0_q3: rendered, not judged in detail (time box).

## Next pass must
1. Cover the V under the closure with the blouse body / placket front (true shaped fill, not a stretched strip),
   or bring the collar stand front lower; keep it above the top button.
2. At the back, do not push the stand up/out: add a downward/inward bias or clamp the push to the neck normal
   in the horizontal plane; smooth the stand top edge.
3. Replace card_in_blouse with a reliable covered-area poke metric (cardigan normals), then gate on it.
4. Fix the crumpled stand on her right (pre-existing in v16) with a local relax of the stand.

## Files
- clips/g23_garments/g23_cmp_*.png, g23_collar_macro.png (try 2); clips/g23_garments/try1/ (try 1 renders)
- scripts/v3_scratch/g23/v20_blouse_rest.npy, island.npy, build_log.json, measure.json, *.out
