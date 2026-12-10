# N3 state (Mon Nov 23 22:44 AUSEDT 2026)

Order N3: prove R3N case D in pose. Result: D is a real gain at the nape in pose; the whole picture is still a FAIL for realism (bald, seam line, body skin detail step).

## Done
1. R3N placed at (0,0,6) yaw -90, same as R3; Body+Face leader = AnimDriver. Bone readback at f150: R3N bones equal R3 (local, no assembly).
2. Neutral key and fill (N3_FillR, N3_Back, transient), same for both actors; both at the origin, visibility toggled per shot. R3N/R3N_B Body MID tint = R3.
3. Shots f150, v3j and v3k: `N3_<pose>_<actor>_<view>.png`, sheets `N3_v3j_sheet.png`, `N3_v3k_sheet.png`, `N3_v3kB_sheet.png` (R3, R3N, R3N_B).
4. Table: `N3_pose.txt`.
5. Case B on `/Game/_Local/MariaElder_R3N_B` (saved): not better than D. Compare `N3_v3k_D_vs_B.png`.
6. Seam line: `N3_line_test.png` (lit, normal pass, base colour pass). The dotted line shows in all three passes, also in base colour. So it is not a texture edge and not a shading seam: it is pinholes through a hairline crack between Face and Body (in pose the border verts part by 0.05-0.09 cm with D; rest gap 0). It shows in neutral light on R3 and R3N.
7. ABP_Face_PostProcess set on the R3N Face component (transient). Compare `N3_v3k_R3N_postprocess_cmp.png`: small change, face tone a little flatter; nape unchanged; line unchanged.
8. `_local/characters/export/MariaElder_R3N_body.fbx` exported with the recorded AssetExportTask method.
9. REBUILD.md part "R3N (case D)" added.

## Editor state at the end
- Saved: `/Game/_Local/MariaElder_R3N` (D), `/Game/_Local/MariaElder_R3N_B` (B).
- LS_V3Proof section is back on v3j (in memory, not saved; it may show dirty). It does not reference v3k now.
- Unsaved in memory: test anims v3k, N1ref, N1case_Rb, N1case_Ka; the other helper's cardigan 5a/7a assets (not touched).
- Level `/Temp/Untitled_1` (transient): R3, R3N, R3N_B all at (0,0,6), AnimDriver, Studio_*, N3_FillR, N3_Back.
- Grooms: groom_asset None on all actors (bald). Hair needs a fresh editor with the character placed first.
- Crash count: 1 of 3 (no new crash).
