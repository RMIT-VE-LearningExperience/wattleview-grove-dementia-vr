# H4 state log (2026-11-24, AUSEDT)

- 00:15 start; read brief, REBUILD H1-H3, v11 NOTES, garments_ue.py, g7_spawn2.py, g8_apply.py.
- NOTE: system clock (`date`, Get-Date) showed 00:22-00:25 for the whole run; times below are step order, not proven clock times.
- step 1: imported SKM_Maria_{Trousers,Blouse,Cardigan}_v11r16 to /Game/_Local/Garments/v11 (deferred Slate post-tick, one FBX per call, read-back next call: scripts/v3_scratch/h4/imp.py, rb.py). Saved one by one.
- step 2: attach.py: SkeletalMeshActors H4_Trousers/H4_Blouse/H4_Cardigan (NOT transient: transient ones vanished), at Body transform, set_leader_pose_component(Body leader, True). Added to the shot show-only list (shot.py).
- step 3: old /Game/_Local/Garments/Mat Plain MIs gave black jagged patches on v11 UVs. First master M_H4_Cloth failed (MP_CUSTOM_DATA0 not in Python API) -> stays in memory, unsaved, dirty; delete_asset False. NOT saved. New master M_H4_Cloth2 (Default Lit, two-sided, fake Fresnel sheen) saved; MIs MI_H4_{Cardigan,CardiganRib,Blouse,Trousers,Button} saved (mis.py).
- step 4: body-through at f0/f150/f300: no body skin shows through. G_HIDE_BODY test (H4_t3_nobody_*) proved the grey band at back neck and the thigh dents are garment geometry. No body copy made.
- first set f150 shot. Fix 1 (worst fault, knit UV distortion on cardigan panels): Cardigan NS 1.0->0.3, Tile 30->45, ColorVar 0.35->0.15; Rib NS 0.4 Tile 50; colours darkened. Better at mid distance, still visible close. No fix 2: remaining worst faults are garment geometry (no editor fix in scope).
- f0 and f300 sets shot and viewed. Hands: f150 clear; f0 left index tip touches/dents left thigh (H4_hands_l_f000); f300 clear, right index tip near a trouser dent, no penetration seen.
- G_HIDE_BODY stayed True across calls (persistent globals) -> 4 shots had no body; re-shot with G_HIDE_BODY=False. Final re-shoot at f150: H4_collar_close, H4_waist_q34, H4_bust_front, H4_nape_back.
- end: use_seq v3k + set_frame(150); read-back next call: head (3.320, 0.527, 142.871) OK; grooms Hair_S_BobLayered, Eyebrows_M_Thin, Eyelashes_S_Sparse, Peachfuzz_M_Thin visible; lights 168/60/48/50/70; garments lead + MI slots OK; M_H4_Cloth2 re-saved (was dirty after MI edits). Dirty left: M_H4_Cloth only. Map /Temp/Untitled_1 unsaved. No callback registered (deferred imports were one-shot).
