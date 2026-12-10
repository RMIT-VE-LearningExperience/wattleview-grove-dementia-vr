# v14 garments — Maria Elder: blouse collar + cardigan pass 2 (helper G14)

Blender-only work (headless Blender 4.5.16). No Unreal call, no change to Content/ or Config/.
Trousers stay v13. Footwear folders belong to helper L14 and were not touched.

## Re-run (one command)

```
sh _local/characters/scripts/garments/v14/run_final.sh
```

This runs `post_v14.py` with the final arguments (collar t5b + pass 2 + export):
`--car_march 1 --leaf_pt 0.061 --leaf_side 0.003 --rneck_nd 0.25 --ha_sh 0.008 --car_cap 0.009
--col_iters 8 --lift_csmooth 16 --p2 1 --export 1`.
It writes `v14_final.blend`, `numbers.json` and `export/MariaElder_{Blouse,Cardigan}_v14.fbx`.

Proof scripts (same folder):
- `clip_v14.py` — the UE clip camera in the 12 UE poses, plus offsets L15/R15 (yaw) and U10/D10 (pitch); modes real, id, skin.
- `p2shots_v14.py --set collar|full|(default hem+cuff) --frames rest,0,240 --modes real,id`.
- `idsheet.py <dir> "<glob>" <sheet.png>` — contact sheets.

Note: the build blend saves `Body` with hide_render=True. Both proof scripts now un-hide it.
The earlier clip proofs (`renders/clip_t4a*`) had NO body, so they are not valid for skin poke.
Use `renders/clip_final` only.

## Method

### Collar (blouse, round t5b)
- Stand re-built against the neck: fold line marched toward the neck surface (`car_march`), the
  front neck clearance cut (`rneck_nd`), the stand height set to 2.0–2.4 cm.
- Leaf re-profiled per azimuth: 3.9–4.4 cm at the back and sides, the points pulled to 6.1 cm
  (`leaf_pt`) with a soft point radius; leaf lifted over the cardigan neck edge (`lift_csmooth`,
  `col_iters`), fold rolled with ~1.5 mm visible cloth thickness.
- Open top button: the V opens from the stand ends; the lower blouse button ~1.1 cm, seated.
- Cardigan neck edge capped under the leaf (`car_cap` 0.9 cm) and pulled nearer to the neck at the
  shoulders (`ha_sh`). The knit, the rib and the strap bands were not moved into the skin.

### Cardigan pass 2 (`--p2 1`, function `p2_pass()` in post_v14.py)
- Hem: the rib band (was 2.15–2.53 cm) scaled to 4.0 cm about its foot. The radius follows the
  original knit radius; the UV moves along its own z gradient, so the texel density is unchanged.
  Knit faces below band-top − 1.2 cm deleted (629); the rest of the knit held inside the band (374
  verts). The band foot rolls inward 3 mm over 7 mm. One layer only.
- Placket: the front layer of the placket strip extended in ~6 mm rows down to the band foot
  (45 faces, z 0.808 → 0.758), UV by an affine fit, weights from the nearest hem verts. The lowest
  button (z 0.807) sits just above the band top (0.797). Button spacing unchanged (~5.3 cm).
- Cuffs: radius = skin + 0.4 cm gap + 0.3 cm cloth, minus a 2.5 mm roll at the wrist end.
  Sleeve knit under the cuff cut (L 122 / R 133 faces) and held in (L 60 / R 68 verts).

## Numbers (rest, final)

| Target | Value | Result |
|---|---|---|
| Stand height 2.0–2.5 cm | 2.02–2.40 | PASS |
| Fold-to-neck ≤ ~1 cm at sides/back | 0.81–1.29 at az 90–260; 1.68 at az 80; 1.58 at az 270 | PASS at back, near-miss at az 80 / 270 |
| Leaf fall back/sides 3.5–4 cm | width 3.9–4.4; vertical back 3.7–4.06, sides 2.4–2.7 | PASS (width), sides vertical lower |
| Leaf fall points 5.5–6 cm | 5.56 / 5.73 vertical (6.37 / 6.48 along the leaf) | PASS |
| Leaf over cardigan edge ≥ 1.0 cm | < 1.0 at az 260 (0.31), 320 (0.56), 330 (−0.38), 340 (−1.83) | FAIL (numeric); no cardigan visible through the leaf in any proof |
| Hem band ~4 cm, one layer | 4.0 cm, one layer | PASS |
| Cuff gap 0.3–0.5 cm | 0.4 cm | PASS |

FBX re-import check (04:07):
- Blouse: slots M_blouse, M_collar, M_btn_b; UVMap; 23 vgroups; 9693 verts; 19003 tris; scale 1.0.
- Cardigan: slots M_cardigan, M_rib, M_btn_c; UVMap; 65 vgroups; 25000 verts; 49994 tris; scale 1.0.
- Armature `root`: 341 bones, scale 0.01. Object names as v13.

## Visual check (renders, looked at full size)

- `renders/clip_final/sheet_c_{real,id,skin}.png`, `sheet_{L15,R15,U10,D10}_skin.png`: 12 poses × 5
  cameras. No skin through the cardigan or the collar at either shoulder. No cardigan through the leaf.
- `renders/close_collar/sheet_collar_{real,id}.png`: front, both shoulders, nape at rest, f0, f311.
- `renders/close_hemcuff/sheet_hemcuff_{real,id}.png`: hem front/left/right, both cuffs at rest, f0, f240.
- `renders/full/sheet_full_rest.png`: front, three-quarter left, three-quarter right.
- `renders/cmp_v13c_v14_collar.png`, `renders/cmp_v13c_v14_front_zoom.png`: v13c vs v14.
- `renders/repro_v13b`, `renders/repro_v13c`: the v13b/v13c faults reproduced before the work.

## Open faults (honest list)

1. FAIL — far collar end at the V (her right) in the clip view, all 12 poses, worst f0–f156:
   the stand front end and the leaf point separate edge-on; a thin slit and a jagged edge show
   (`renders/clip_final/zoom_f0000_farleaf.png`, `sheet_farleaf.png`, close views `renders/vend/`
   from `vend_v14.py`). Front views are clean.
   Test 04:15: `--cend_smooth 4` (smooth 822 collar verts at the -X front end; tag `cend`,
   `v14_final_cend.blend`, `renders/vend_cend/`) did NOT close the stand notch, made the leaf point soft
   and opened a see-through spot at the leaf point. Rejected; the option stays in post_v14.py with
   default 0 and is not in run_final.sh. The final FBX files do not include it. A real fix needs the
   stand front end re-built (end cap joined to the leaf point), not smoothing.
2. Leaf cover over the cardigan neck edge < 1.0 cm at az 260 and 320–340 (numeric; not visible).
3. Fold-to-neck 1.58–1.68 cm at az 80 / 270 (target ~1 cm).
4. Synthetic head turn ±20° (not a UE pose): stand pokes into the neck (gap −0.03 / −0.22 cm).
5. Small scallops on the fold edge at the nape sides (`close_collar/rest_nape_real.png`).
6. Hem: a small knit ledge at the band top; visible only at close range.
7. Cuff: a slight step where the sleeve meets the cuff top in f0 / f240.
8. `cuffin_*` cameras aim poorly in the posed frames (proof flaw, not a mesh fault).
9. Neck: a semi-transparent band across the neck in all renders. This is the FaceHead/Body
   overlap, not a garment fault.
10. Below the chest (full views): the cardigan body is smooth with no visible knit at 2.8 m; the
    placket rib lines read well; trousers (v13) show a dark mark at the hip in the
    three-quarter right view.
11. Stray folder `C:\garments\v14\renders\repro_v13c\` (PNG only) from an early quoting fault.
    Its removal was refused by the deny list and was not retried. The user must delete `C:\garments`.

## Round log (clock times, 2026-11-24; times before 04:00 are approximate)

- 03:32 start; read brief, v13 scripts.
- ~03:40 v13b / v13c faults reproduced (`renders/repro_v13b`, `repro_v13c`).
- 03:45–03:58 collar rounds t1 … t5c; t5b chosen.
- ~04:00 pass-2 code (`p2_pass`).
- 04:02 p2a (hem band only 2.3 cm, placket empty) → fixed.
- ~04:04 p2b (4 cm hem, placket rows, snug cuffs); v13c comparison renders.
- ~04:06 final build with p2 + export.
- 04:07 FBX re-import verified; clip_final and close views started (with the body).
- 04:10 full-figure views; contact sheets; visual review; NOTES.md.
- 04:15 far-V collar end test (`--cend_smooth 4`) built and rendered; rejected (see open fault 1).
- 04:16 end.
