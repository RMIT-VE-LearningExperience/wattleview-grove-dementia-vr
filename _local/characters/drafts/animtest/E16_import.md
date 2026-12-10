# E16 — import garments v16, armpit hide mask, proofs on v3n

Date 2026-11-24. Editor UE 5.7.4, /Temp/Untitled_1 (not saved). No commit. No crash. No refused call.

## Assets (deferred import e16/imp16.py, skeleton metahuman_base_skel, no new skeleton/physics asset)
| Asset | .uasset mtime | size |
|---|---|---|
| /Game/_Local/Garments/v16/SKM_Maria_Cardigan_v16 | 2026-11-24 05:57:09 | 7.6 MB |
| /Game/_Local/Garments/v16/SKM_Maria_Trousers_v16 | 2026-11-24 05:57:09 | 3.5 MB |
| /Game/_Local/Garments/v16/SKM_Maria_Blouse_v16 | 2026-11-24 05:57:09 | 2.9 MB |
Results: e16/imp_{Cardigan,Trousers,Blouse}.txt = imported + done. Footwear stays v14.

## Material map (by slot, on the mesh assets and as component overrides)
- Cardigan: M_cardigan -> v11/Mat/MI_H5_Cardigan, M_rib -> MI_H5_CardiganRib, M_btn_c -> MI_H5_Button
- Trousers: M_trousers, M_waistband -> v11/Mat/MI_H5_Trousers
- Blouse: M_blouse, M_collar -> v12/Mat/MI_H10_Blouse_C1, M_btn_b -> v12/Mat/MI_H6_BlouseButton
Actors H4_Cardigan/Trousers/Blouse swapped to v16; leader SkeletalMeshComponent0 set again.

## Armpit repair (body show-through, cause per P16 = BODY mesh through cardigan)
Method: transient hide mask on the R3N Body MID (param HideMaskTexture, <0.1 = culled). No asset saved.
Mask: e16/pitmask.py (Blender, v16_work.blend body at rest, UDIM 1002, frac u).
Chosen: e16/pitmask_r13e.png = R 13 cm, 2048 px, extra balls "0:-6,0:-12,6:-8,10:-14";
hides L 2875 / R 2848 verts, z 81.2-119.7 cm, 10565 tris. Tried: r9, r13, r13d.
Result: grey patch mostly gone. f0/f240 left pit clean. f150: small grey sliver L (side close pitL)
and R (back-3/4 close pitRb); not visible in the full 1080 left view. Cuffs, neck, hands unchanged.
Not done (time box): clavicle / upper-arm offset test (step 5b).

## Faults seen (stills)
1. FAIL: new boxy plateau on the cardigan front belly (hard top edge at underbust, vertical edge).
   Same with and without mask -> v16 cardigan geometry. Not in P16 v14.
2. Residual pit slivers L/R at f150 (above). R pit: spiky knit normal artifacts at all frames.
3. Cream band at both heels above the slippers. Dark speck back right thigh (known).
4. Small notch at back left armpit seam (upback). Knit moire/blotches on shoulders. Bust shade line (known).

## Measures f150 (e16/meas_e16.py -> clips/e16_proofs/e16_measures.json)
Stature 154.01, CVA 37.26, occiput-wall 11.33, buttock 0.67 in front of upper back, lean -0.15,
kyphosis 31.83 (P16 18.9: T12 tangent -4.85 sits on the changed v16 cardigan back; pose same),
width deltoid 38.67 @ z106.5, shoulder top 33.67, bust 42.83, waist 38.5, hip 44.67, hand-thigh 0/0, knees 8.72/6.98.

## Stills (_local/characters/clips/e16_proofs/)
a_f{0,150,240}_{front,left,right,back,q3p}.png (mask r13e), m_a_f150_*.png, f*.json,
e16_pit{L,R}_f{0,150,240}, e16_{pitLb,pitRb,upback,upbackL,underbust,legsL,legsB}_f150, nape_e16_f150,
nomask_*/r13e_underbust (compare), only_* (diagnosis), e16_contact.png, e16_before_after_left.png.

## End state (verified, read-only)
LS_V3Proof open @150; face_mode leader (SkeletalMeshComponent0). Dirty: M_H4_Cloth, /Temp/Untitled_1.
CLIP_HANDLE None. Capture (189.17,-24.63,145.40) yaw 172 fov 19 PERSPECTIVE. Floor z 4.907.
4 garments visible: Cardigan/Trousers/Blouse v16, Footwear v14. Mask r13e still ON (Body MID, Texture2D_11).
Mask off: exec e16.py; e16_settex(None) (T_Flat_White_C).

## Clip render recipe v3n + v16 (editor Python, scripts/v3_scratch/)
1. `G_FACE_MODE='anim'`; exec `p16/face_mode_v3n.py` (opens LS_Clip24_Blink_v3n).
2. exec `e16/e16.py`; `e16_settex(r'<proj>/_local/characters/scripts/v3_scratch/e16/pitmask_r13e.png')`.
   Per-actor transient override: apply again after any sequence open, face-mode change or MID rebuild; check
   Body MID HideMaskTexture != T_Flat_White_C before render.
3. `G_MAKE_SEQ=False; G_RUN=<name>; G_OUTD=<dir>; G_FRAMES=312; G_TICKS=3; G_WARM=16; G_RESTORE=True`; exec `e14/clip14e.py`.
4. `G_FACE_MODE='leader'`; exec `h9/face_mode.py`.
