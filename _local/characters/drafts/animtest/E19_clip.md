# E19 clip v5 (v3n, cardigan v17, trousers v16, blouse v16, footwear v14)
Steps: face_mode_v3n (anim); e16_settex mask r13e again (Texture2D_12); clip14e.py unchanged, 312 frames, 445 s, done, no error.
Out: clips/clip_v5/frames (312 PNG 1920x1080, all load), Maria_clip_v5.mp4, Maria_clip_v5_grade.mp4 (v4 grade), mux copy e19/mux_v5.sh.
QC: PASS with warnings (no audio stream). Sheet clips/qc/Maria_clip_v5.sheet.jpg. ffmpeg printed 'png chunk too big' (benign, all frames decode in PIL).
Posture sheet: clips/clip_v5/posture_sheet_v3n.png (front crop uses fixed box, bg is a gradient); script e19/posture.py.
Restore: LS_V3Proof f150, face leader, capture props, CLIP_HANDLE None, mask ON, dirty M_H4_Cloth + /Temp/Untitled_1.
Refused calls: none. Crash: no.
