# N5 state (started Mon Nov 23 23:10 AUSEDT 2026)

## Part 1, step 1-2 (23:20)
- Editor alive. R3N Body = `SKM_R3N_Body_SeamFixW` (in memory), Body slot 0 MID `MID_MI_Skin_Body_MHC_VT_Editable_1`, Face slot 0 MID `MID_MI_Skin_Head_UI_LOD0_Editable_1`.
- Full param dump: `scripts/v3_scratch/n5/mids_before.json` (script `n5/dump_mids.py`).
- Main differences: Face base colour = transient `T_Face_Editable_Basecolor_9` (1024) + `Color_CHEST` = `T_Skin_V1_Chest_BC` (2048); Body base colour = `Basecolor VT` `T_Skin_V1_Body_BC_VT` (2048) x tint (0.955,1.055,1.15)/sat 0. Face normal = `T_Face_Editable_Normal_13` + `Normal_CHEST` `T_Chr0021_Chest_N`; Body normal = `T_Chr0021_Body_N_VT`. Micro: Face masks C,D on, tiling 44; Body masks A,B on, tiling 70.
- Before pictures: `N5_tone_before_shoulder.png`, `N5_tone_before_chest.png` (same as N4 after).
- Measure: `n5/measure.py` (patch 40x40, Body B / Face F).
  - shoulder: dE2000 3.43 (dE76 6.35); detail B 0.805 / F 0.836 (ratio 0.96)
  - chest: dE2000 2.44 (dE76 4.15); detail B 1.219 / F 0.796 (ratio 1.53)
- Original Body tint to restore: Basecolor Global Multiply (0.955,1.055,1.15,1), Basecolor Global Saturation 0.

## Test a (23:24): Body tint (1,1,1,1)/sat 0 (pictures `n5/t/N5_ta_*.png`)
- shoulder: dE2000 3.43 -> 1.20; detail ratio B/F 1.00
- chest: dE2000 2.44 -> 0.51; detail ratio B/F 1.59 (Body side has more pores/lines; Face chest smooth)
- Colour step = the hand-set Body tint. Detail step on the chest remains.
- LIVE NOW: R3N Body tint is (1,1,1,1)/0 (R3 and R3N_B unchanged).

## Tests b1-b10, c1-c4 (clock from `date`: 23:17; the 23:20/23:24 times above are wrong, not from `date`)
Pictures `n5/t/N5_tb*_*.png`, `N5_tc*_*.png`. Ratio = detail B/F.
- b1 Face micro tiling 70: shoulder 1.14, chest 1.70 (Face loses detail). Back to 44.
- b2 Face ChestNormalIntensity 2, b4/b5 Face Micro MaskA/B 1, b6 Face Normal Body Chest/Neck 2, b10 Face Normal Global 2: no effect on Face chest detail (0.80-0.81).
- b3 Face Micro Skin Normal Strength 1.4: chest F 1.043 (ratio 1.23), shoulder F 1.35 (overshoot, 0.62).
- b7 Body micro 0: shoulder B 0.69; b8 Body Normal Global 0: chest B 1.044 (ratio 1.30). b9 Face Micro Cavity Color 0.8: darkens Face, dE 2.87. All restored.
- Body chest detail floor is about 1.04 with all Body normals off: it lives in the Body base colour/cavity VT (crepe, pores). Face chest detail max is about 1.04 (1024 preview textures).
- c1 F micro 1.2, B normal 0.6, B micro 1.0: sh 1.22/0.79, ch 0.49/1.32
- c2 F micro 1.35, B normal 0.3, B micro 1.5: sh 1.15/0.93, ch 0.50/1.28
- c3 F micro 1.25, B normal 0.4, B micro 1.1, B Fake AO 0.7: sh 1.19/0.79, ch 0.50/1.28 (Fake AO no effect)
- c4 = FINAL: Body tint (1,1,1,1)/0, F micro 1.35, B normal 0.6, B micro 1.5, B Fake AO 1.0: sh dE00 1.20 / ratio 0.92, ch dE00 0.49 / ratio 1.32.
- After pictures (animtest): N5_tone_after_{shoulder,chest,nape,bust}.png. Look: shoulder no step; chest faint texture change at the border (FAIL for detail); nape and bust face/neck not broken.
- LIVE NOW: R3N MIDs at c4 values. Next: REBUILD.md N5 part, then Part 3.

## Done (23:19 from `date`)
- REBUILD.md: part "N5. Skin tone match (Face/Body)" and "N5-P3" written. Extra side view N5_tone_after_side.png: no step at the neck base.
- Part 3 done: data in `scripts/v3_scratch/data/`, 44 scripts point there, no scratchpad path left. Nothing missing.
- git status: only ` M Config/DefaultEngine.ini`, `?? Content/Characters.umap`. Nothing saved in the editor. R3N MIDs live at the c4 values.
