# H5 state log (2026-11-24)

- call 1: state confirmed. Map /Temp/Untitled_1; grooms Hair_S_BobLayered, Eyebrows_M_Thin, Eyelashes_S_Sparse, Peachfuzz_M_Thin; Body SKM_R3N_Body_SeamFixW; head socket (3.320,0.527,142.871) = v3k f150; H4 garments with MI_H4_* slots; lights 168/60/48/50/70 all channel 0; no callback; dirty only M_H4_Cloth.
- step 1 band test (nape view az155 dist90, show-only list omission, no visibility flag changed so nothing to restore): Body omitted -> band STAYS (H5_band_nobody); Blouse omitted -> band STAYS (H5_band_noblouse); Cardigan rib slot dark -> band STAYS (H5_band_ribdark); Body+Cardigan omitted -> grey band + pink skin piece still float at the neck base (H5_band_blouseonly_crop); Face omitted -> band GONE, collar meets cardigan cleanly (H5_band_noface_crop). CAUSE = the Face component (FaceMesh_0): its neck/shoulder skirt below the neck seam is grey (vest region) and pokes out between collar and cardigan neckline. Not the body, not the blouse. Also seen: the blouse body is a jagged partial shell (only collar + front panel); the cardigan covers it.

## Step 2 result (cloth v3)
- M_H5_ClothTri saved (Cloth model, Fuzz->SubsurfaceColor, triplanar on PreSkinned pos/normal via VertexInterpolator).
- MIs saved: MI_H5_Cardigan (Color .58,.27,.29 Fuzz .32,.2,.21 Tile 50 NS 1.5 CV .45), MI_H5_CardiganRib (.48,.215,.235 / Tile 45 NS 1.6 CV .5), MI_H5_Button (.50,.23,.25), MI_H5_Blouse (.77,.64,.43 Tile 120 NS .5), MI_H5_Trousers (.03,.03,.033 Tile 120 NS .6). Set on H4_* slots (not saved: actors are transient).
- Pictures: H5_mat_bust_front.png, H5_mat_collar_close.png (= iteration 3).

## Step 3 result (wall shadow)
- Studio_Key: lighting channel 1 only (set_lighting_channels(False,True,False)).
- Body, Face, Hair, Eyebrows, Eyelashes, Peachfuzz, H4_Trousers/Blouse/Cardigan: channels 0+1. Panels stay on 0.
- Key shadow on wall gone, figure lighting same; backdrop went near black (H5_wall_after.png).
- A second shadow from N3_FillR remained -> N3_FillR also channel 1 only (H5_wall_after3.png).
- New light H5_Backdrop: SpotLight at (-120,90,175) aimed at (-300,150,135), 15 cd, outer 32 / inner 8, atten 600, no shadows, channel 0.
- Before/after: H5_wall_before.png, H5_wall_after.png, H5_wall_after2.png, H5_wall_after3.png (start cam az -35 dist 330 aim_dz -14 HFOV 19).

## Step 4 partial
- N3_FillR 50 -> 65 cd. Studio_Rim stays 48. Rim 48/90 shots NOT made (time limit).

## Steps 5, 6 NOT done (40 min limit reached).

## End state
- v3k frame 150, head (3.320, 0.527, 142.871) read back. Grooms present. No callback. Dirty: only M_H4_Cloth (not saved).

## Phase 2 (2026-11-24, start 00:39:01)
- Colour, backdrop, rim test (H5_rim48/H5_rim90), clip_render_h5.py, 9-frame spread: done. See REBUILD.md "# H5 phase 2".
- Faults in spread: grey Face skirt band at shoulders/neckline (all frames); jagged torn blouse collar tip at her left (all); seam line on cardigan front band; f0-f117 frame bottom cuts across the bust curve; hair top ~8-10 % at f0-f117 (target 6-8); cardigan reads light pink-lilac in the clip light, knit not visible at this distance; neck skin reads red and mottled in side view.
- Full 312-frame render NOT started.
- End state: v3k f150, head (3.320,0.527,142.871), grooms 4, Studio_Rim 48, no callback, G_HIDE_BODY False, dirty only M_H4_Cloth (not saved).

## Phase 3 (start 00:44:39)
- Band = Face slot 0 head skin (no override). Colours saved (see REBUILD.md # H5 phase 3). Camera tighter. Contrast A/B shot, lights back to A. spread2 done. Full render NOT started.
- End state: v3k f150, head (3.320,0.527,142.871), grooms 4, Rim 48, Fill 60, FillR 65, no callback, G_HIDE_BODY False, dirty only M_H4_Cloth (not saved).

## Phase 4 (start 00:48:57)
- Safety clip v1 rendered and muxed (see REBUILD.md # H5 phase 4). Lights standard now Fill 44 / FillR 48 / Rim 48.
- Faults in v1: grey head-skin band at the shoulders, torn collar tip at her left, grey area inside the neckline in the side frames. No pops, hair and garments in all frames.
- End state: v3k f150, head (3.320,0.527,142.871), grooms 4, no callback, G_HIDE_BODY False, dirty only M_H4_Cloth (not saved).
