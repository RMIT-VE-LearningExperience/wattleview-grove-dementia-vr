# Targets round 1: notes (2026-11-23)

Sheets: `Maria40_choice.jpg`, `David_choice.jpg`, `Enzo_choice.jpg` (Neda crop, then T1/T2/T3 as front bust and 3/4),
`Maria40_body.jpg`, `David_body.jpg`, `Enzo_body.jpg`. Single captures: `work\<Name>_T<n>_<front_face|three_quarter_face|front_bust|front_body>.png`.
Assets (saved): `/Game/MetaHumans/Src/Maria40_T1..T3`, `David_T1..T3`, `Enzo_T1..T3`. No old draft was changed or deleted.

## Method (same for all)
1. Face target = weighted mean of preset face meshes − k × AGE, where AGE = mean(Walter, Lorenzo, Grace, Sook-ja) − mean(Bruce, Orlando, Aera, Tuya).
   Script: `_local\characters\scripts\round1_targets.py` → `cache\verts_<Name>_T<n>_target.json`. Positive k makes the face younger.
2. Base asset = one preset (duplicate), body values, skin, eyes, makeup, grooms (`round1.build_base`, `variants.skin`, `round1.eyes_from`, `round1.makeup`, `round1.grooms`).
3. Conform: `round1.fit_target` (vfit, alignment NONE, high frequency on, z shift by the neck-base difference), then `commit_face_state`.
   T2, T3 are copies (`duplicate_asset`) of the in-memory state after each fit; T1 is the last fit, saved in place.
   The `.uasset` sizes of T1/T2/T3 differ for each character, so each copy holds its own face (not checked by a re-load).
4. **Iris:** set by a copy of iris, pupil and cornea from a preset (`round1.eyes_from`), before placement. A direct iris u/v commit on an
   already placed actor did not show in the captures, and some presets have pupil dilation near 1 (eyes read black). Values are in each recipe.
5. **Body skin fix:** `body_texture_index = 0` and the same skin u/v as the face (`variants.skin(..., body_tex=0)`), roughness 1.0.
   The old drafts had a body texture index that read orange. Result: David and Maria agree face to body. Enzo does not fully agree (see Enzo).

## Maria ~40 (target 36-40, Southern Italian)
Common to T1-T3: base preset Jelena. Body Height 157, Fat 0.3, Muscularity −1.2, Masculine/Feminine 1.3.
Skin u 0.32 v 0.42, face texture 9, body texture 0, roughness 1.0. Eyes from Celeste: dark brown with visible iris texture (not near black).
Makeup: lips NATURAL, opacity 0.3, colour (0.55, 0.25, 0.27); blush ANGLED 0.1. Grooms: Hair `WI_Hair_M_BobCurly`, Eyebrows `WI_Eyebrows_M_Full`,
Eyelashes `WI_Eyelashes_L_SlightCurl`; beard, mustache, peachfuzz cleared. Hair colour Melanin 0.9, Whiteness 0, Lightness 0.18.

| Variant | Face mix | Age k | Read |
|---|---|---|---|
| T1 | Jelena .40 / Celeste .35 / Vivian .25 | 0.10 | Middle choice. Oval, narrow lower face. Nearest to Neda in face shape. |
| T2 | Jelena .55 / Celeste .30 / Vivian .15 | 0.20 | Narrowest, most refined nose, youngest. |
| T3 | Celeste .55 / Vivian .25 / Jelena .20 | 0.20 | Wider, fuller face and cheeks; softer. |

My read: T1 is nearest (oval face, straight nose, adult but not tired). Still wrong on all three: the hair is straight and flat, not thick
curly volume; the brows read thinner than "strong dark brows"; the skin reads pale, not warm olive (a higher u, for example 0.38, is the next test).
Marked assumption followed: build 36-40 (Maria_40.md, age conflict 2). Photo-period conflict (1950s vs 1980s styling) not decided; the hair here is neither.

## David (fair white Australian, 30-34)
Common: base preset Orlando (not draft C, no Mateo). Body Height 178, Fat 0.15, Muscularity −0.2, Masculine/Feminine −1.2.
Skin u 0.21 v 0.47, face texture 72, body texture 0, roughness 1.0. Eyes from Orlando: iris primary (0.45, 0.60), secondary (0.30, 0.42): light grey-green.
No makeup. Grooms: Hair `WI_Hair_S_SideSweptFringe`, Eyebrows `WI_Eyebrows_M_Natural`, Eyelashes `WI_Eyelashes_S_Fine`; beard, mustache, peachfuzz cleared.
Hair colour Melanin 0.7, Whiteness 0, Lightness 0.35 (mid brown).

| Variant | Face mix | Age k | Read |
|---|---|---|---|
| T1 | Orlando .70 / Bruce .30 | 0.15 | Broadest jaw, most "open" face. |
| T2 | Orlando .55 / Victor .25 / Bruce .20 | 0.15 | Middle; most balanced. |
| T3 | Victor .50 / Orlando .30 / Bruce .20 | 0.10 | Longest, narrowest face; sharper. |

My read: T2 is nearest (fair, light eyes, side-parted mid-brown hair). The three differ less than the Maria set; the main change is face width.
Still wrong: all read late 30s, not early 30s; the skin is a little ruddy (v 0.47; v 0.42 is the next test); Neda's David has a softer, rounder face.
Assumptions followed: hair mid-to-dark brown (conflict 1), age 30-34 (conflict 3). No glasses (timing conflict 2, not decided).

## Enzo (~40, Italian)
Common: base preset Lorenzo (no Mateo share). Body = David's (Height 178, Fat 0.15, Muscularity −0.2, Masculine/Feminine −1.2).
Skin u 0.42 v 0.40, face texture 72, body texture 0, roughness 1.0. Eyes from Lorenzo: iris primary (0.83, 0.50), secondary (0.83, 0.40): warm mid brown.
No makeup. Grooms: Hair `WI_Hair_S_SweptUp`, Eyebrows `WI_Eyebrows_M_Thick`, Eyelashes `WI_Eyelashes_S_Fine`; beard, mustache, peachfuzz cleared.
Hair colour Melanin 0.88, Whiteness 0, Lightness 0.2.

| Variant | Face mix | Age k | Read |
|---|---|---|---|
| T1 | Orlando .35 / Lorenzo .30 / Dominic .20 / Jorge .15 | 0.30 | Widest cheeks, fullest lower face. |
| T2 | Lorenzo .40 / Orlando .35 / Victor .25 | 0.30 | Longest and leanest face, strongest nose. |
| T3 | Lorenzo .35 / Orlando .30 / Jorge .20 / Bruce .15 | 0.35 | Between T1 and T2; a little younger. |

My read: T2 is nearest (long lean face, strong nose, dark hair). Still wrong: all read mid-40s; the neck keeps old-age lines from the elderly
Lorenzo base (the face fit does not change the neck skin detail); the hair is swept up and short, without the front wave of Neda's Enzo;
**the body reads orange against a paler face** at u 0.42 (body texture 0 did not fix it here). Next test: u 0.38, v 0.36, and a younger base preset (Orlando) for the neck.
Assumption followed: dark hair at about 40 (conflict 1: VP2 "grey hair"); grey is one groom colour change. Photo period not decided.

## What the tools cannot do (here)
- A groom with set curls (Maria) or a true front wave (Enzo): the stock grooms are the only choice; no groom styling.
- Neck and body skin age detail: the face fit changes the face mesh only; neck detail stays from the base preset.
- A direct iris colour on a placed character did not show; the copy from a preset is the safe path.
- The photo look (period grade, grain, frame) and clothes: render and comp work, not in this round.

## Not verified
- A re-load of T2/T3 from disk (I checked only that the file sizes differ).
- The `verts_Maria40_final.json` cache equals the T1 fit; the final choice is not made.

---

# Elderly Maria (80-85), round 1 redo (2026-11-23)

Sheets: `MariaElder_choice.jpg` (Neda front and profile, then T1/T2/T3 as front bust, 3/4, profile),
`MariaElder_body.jpg` (Neda front and side, then the body front and side), `MariaElder_hair_best3.jpg` (groom test).
Single captures: `work\MariaElder_T<n>_<front_bust|three_quarter_face|profile_face|front_body|profile_body>.png`.
The older bald captures are kept in `work\bald\`. Assets (saved): `/Game/MetaHumans/Src/MariaElder_T1..T3`. `MariaElder_G` was not saved.
No clothes, no bruise. The asset had an "Outfits" slot (the white T-shirt); it is cleared in T1-T3, so the captures show the base underwear.

## Face: region-mask target (script `elder_targets.py`)
Target = base + LOW mask x (LOW source - base) + MID mask x (MID source - base) + age terms, then a worry brow.
All source heads are moved to the base centre and scaled to the base size first.
- LOW mask: cheeks, jowls, mouth, chin, jaw (front half, z -12.5 .. +2.5 cm, fades at the ears). Source: older, heavier presets.
- MID mask: nose and eyes (an ellipse that stops under the brow, so the brow stays from the base). Source: Southern European presets, plus k x AGE.
- AGE = mean(Walter, Lorenzo, Grace, Sook-ja) - mean(Bruce, Orlando, Aera, Tuya).
- Worry brow: inner brow ends up 0.5 cm, outer ends down 0.15 cm (tired and worried, not stern).

| Variant | Base (whole head) | LOW (jowls, mouth) | MID (nose, eyes) | MID age k | Global age k |
|---|---|---|---|---|---|
| T1 | Grace .6 / Jelena .4 | Lani .6 / Grace .4 | Celeste .6 / Lorenzo .4 | 0.7 | 0.10 |
| T2 | Grace .5 / Celeste .3 / Vivian .2 | Lani .8 / Sook-ja .2 | Lorenzo .5 / Jelena .5 | 0.6 | 0.15 |
| T3 | Grace .7 / Jelena .3 | Lani .5 / Grace .5 | Jelena .4 / Celeste .3 / Walter .3 | 0.6 | 0.20 |

Conform: `round1.fit_target` (vfit, alignment NONE), then `commit_face_state`.

## Common values (T1-T3)
- Skin: u 0.22, v 0.36 (light warm olive), face texture 121 (crepey, aged), body texture 0, roughness 1.10. Face and body agree.
- Eyes: iris primary (0.93, 0.24), secondary (0.95, 0.17): dark brown; the iris texture shows, it does not read black.
- Makeup: none.
- Hair: `WI_Hair_S_BobLayered`, Melanin 0.08, Whiteness 1.0, Lightness 0.92 (silver-white).
- Brows: `WI_Eyebrows_M_Thin`, Melanin 0.25, Whiteness 0.7, Lightness 0.6 (sparse grey).
- Body: Height 154, Chest 92, Underbust 80, Waist 82, High Hip 95, Hip 98, Thigh 48, Across Shoulder 26, Bicep 26.5,
  Wrist 14.6, Forearm 20.5, Neck to Waist 30.6, Shoulder to Apex 28.5, Neck Length 5, Fat 0.4, Muscularity -1.5, Masculine/Feminine 1.1.
- Measured: 154.7 cm tall, head 21.9 cm = **7.0 heads**.

## Groom test (all plausible stock grooms, white)
Tested with hair: S_BobLayered, S_SweptUp, M_Layered, M_BobMessy, S_Messy, BobCurly, Updo, PulledBack.
Rejected without a test: BobStraight (sleek, long), LowPonytail and UpdoBuns (tied back; the script says it covers the ears, nape length),
RecedeMessy (male balding), Pixie (too short). Best 3 on `MariaElder_hair_best3.jpg`:
1. **S_BobLayered (chosen):** brushed back, covers the top of the ears, nape length, a little untidy.
2. S_SweptUp: back and up with volume on top, but the ears are partly open.
3. M_Layered: soft and covers the ears, but too long.

**Hair method (important).** A groom shows only for the first groom assembly in an editor session. A groom swap in the same session stays bald.
Each groom and each variant needs an editor restart: place the character, apply the grooms, wait 45-60 s, `studio.wake_hair()`,
a test capture, `studio.wake_hair()` again, then the real capture. After one wake only, the hair is bald. Script: `hairloop.py`.

## My read
- Good: the age reads 75-85. Light warm olive skin, crepey neck, jowls, thin lips with the corners down, a strong nose in profile,
  dark brown eyes. The body has a full low bust, a soft belly, thin wrists and narrow shoulders. Face and body skin agree.
- T1 / T2 / T3 differ only a little (the base is mostly Grace in all three). T2 has the strongest nose and the heaviest jowls; T1 is softest.
  My pick: **T2**, nearest to "strong Italian nose, jowls".
- Still wrong: the hair falls forward and to the side more than "brushed back with volume on top" (Neda has a clear back sweep;
  no stock groom does this and also covers the ears). The lids are not as heavy and the eyes not as deep-set as the script asks.
  The face reads more tired-neutral than worried. The nose tip reads a little red.

## Questions answered
- **Can MetaHuman Character 5.7 conform to an imported head mesh? YES.** `import_from_template` (the mesh must have MetaHuman topology),
  `import_from_face_dna`, and `conform_body` for the body. A sculpted mesh from Blender or a scan wrap is a valid next step for the lids and eyes.
- **Pose and stoop: not possible here.** There is no pose API in the character editor (A-pose only). The stoop and rounded shoulders of
  osteoporosis need an animation pose (Control Rig or a posed animation) on the assembled character. This is a later step.

## What the tools cannot do (elder)
- A groom styled to "brushed back with volume on top AND covers the ears": stock grooms only, no groom styling.
- A pose or stoop in the character asset (see above).
- A groom swap in one editor session (see the hair method).
- Heavier upper lids: the face fit moves the mesh only near the target; very heavy lids need a sculpt or an imported head mesh.

# Bodies, heights and garment measurements (2026-11-23)

Sheets: `Maria40_body.jpg`, `David_body.jpg`, `Enzo_body.jpg` now have a second row: front body, side body, bust
(captures in `work\<asset>_{front_body,profile_body,front_bust}.png`). The old front-only sheets are kept in
`work\old_sheets\`. `MariaElder_body.jpg` already has front and side. All A-pose (no pose API).

Measure method (`hairloop.measure`): height = scalp top of the face mesh minus the sole (body mesh bounds);
head = scalp top minus the chin (lowest front-midline face vertex, max 12 cm below the nose tip). Hair not included.

| Asset | Measured height | MetaHuman Height | Head | Heads |
|---|---|---|---|---|
| MariaElder_T1-T3 | 154.7 cm | 154 | 21.9 cm | 7.0 |
| Maria40_T1 | 159.6 cm | 157 | 23.3 cm | 6.86 |
| David_T2 | 179.3 cm | 178 | 23.0 cm | 7.80 |
| Enzo_T2 | 183.4 cm | 178 | 22.6 cm | 8.12 |

The measured height is 1-5 cm above the MetaHuman Height value: the face fit moves the head up.

## Garment-maker measurements (cm, from `get_body_constraints`)

| Asset | Height | Chest | Waist | Hip | Across shoulder | Arm (upper + lower) | Inseam |
|---|---|---|---|---|---|---|---|
| MariaElder_T1-T3 | 154 | 92 | 82 | 98 | 26 | 52.6 (30.5 + 22.1) | 64.6 |
| Maria40_T1 | 157 | 78.1 | 66.8 | 92.8 | 25.2 | 53.3 (31.0 + 22.3) | 65.7 |
| David_T2 | 178 | 110.7 | 95.1 | 99.6 | 37.6 | 59.8 (34.4 + 25.4) | 75.0 |
| Enzo_T2 | 178 | 117.0 | 106.1 | 110.3 | 37.4 | 62.4 (37.1 + 25.3) | 75.4 |

"Across shoulder" is the MetaHuman constraint (back shoulder point to shoulder point), not a full shoulder width.

**Problem: Enzo_T2 does not equal David_T2.** Chest +6.3, waist +11, hip +10.7, arm +2.6, height +4 cm.
The target says the bodies must be identical (shared rig, VP2 cross-fade). Enzo_T2 also reads stocky with a belly.
I did not change the asset (hard rule: do not change the assets in `Src`). Next step: give Enzo the David body values
(Height 178, Fat 0.15, Muscularity -0.2, Masculine/Feminine -1.2), refit the face with the z shift, and measure again.

# Maria ~40: what makes her read Southern Italian (2026-11-23)

Cues of the target (from `targets\Maria_40.md`):
1. Oval face, defined cheekbones, a narrower lower face.
2. A refined, prominent, straight nose with a high bridge (the strongest cue in profile).
3. Dark brown almond eyes, set under a defined brow ridge.
4. Dark, full, arched brows.
5. Full, defined lips.
6. Light warm-olive skin (not pale, not orange, not ruddy).
7. Thick, dark, curly or wavy hair with volume.

What Maria40_T1 does now: Jelena / Celeste / Vivian face base, Celeste eyes (dark brown), skin u 0.32 v 0.42,
an oval face with a narrow lower face. Cues 1 and 3 are met.

My read of the new bust: **she does not read Southern Italian yet.** She leans Latin American or Indigenous,
which the target forbids. The causes:
- The nose bridge is low and the mid-face is flat. The nose is not prominent in profile. (cue 2)
- The brows are thin and light. (cue 4)
- The hair is straight and black with a side fringe, not thick dark curls. (cue 7)
- The skin reads pale-tan, not warm olive. (cue 6)
- The neck creases are heavy for 40.

Fix order for the next round: (1) a nose and brow-ridge region from a European source (Celeste or Vivian nose
with more bridge), (2) a thick dark brow groom, (3) a curly or wavy stock groom in dark brown, not black,
(4) skin u about 0.38, (5) a younger neck texture.

# Elderly Maria round 2 (2026-11-23) — sheet `MariaElder_round2.jpg`

Judged against the script (`targets/Maria_Elderly.md`) first, frame A next. Neda = inspiration only.

## Script points
- Age 80-85: R2A reads about 78-82, R2B about 78-80. At the lower edge, not the centre.
- Small, soft, unsteady body with a stoop: GAP. The character asset has no stoop control; it is a pose/animation job.
- Anger and fear at 0.5-1 m without caricature: the neutral face is soft. Not tested with expressions.
- Brushable hair: S_BobLayered, Melanin 0.12, Whiteness 0.93, Lightness 0.7, Redness 0. Reads light grey. No dark-strand control (ombre and highlights are off).
- Hands, forearms, cuffs for VP2: body texture index 8 adds age creases on the arms (index 0 and 3 do not). Hands not checked close up.

## Assets (new, saved; T1-T3 unchanged)
- `MariaElder_R2A` (best): target `verts_MariaElder_R2A_k8_target.json` (base Grace .5 / Celeste .3 / Vivian .2; LOW Lani .6 / Grace .4; MID Celeste .5 / Lorenzo .3 / Vivian .2, MID age 0.6; global age 0.8).
- `MariaElder_R2B` (alternative, no Grace anywhere, also not in the AGE vector): base Vivian .4 / Celeste .3 / Jelena .3; LOW Lani .6 / Vivian .4; MID Celeste .5 / Vivian .3 / Lorenzo .2.
- Script `scripts/elder_targets_r2.py`. Shape terms: jowl 0.4 cm out / 0.3 cm down; cheekbone hollow fill 0.3 cm; lower face 5 % shorter (0.6 cm); upper lid 0.2 cm down / 0.1 cm forward, more at the outer part.
- Age k 0.8 showed no mesh defects, so k 0.8 is kept. k 0.5 targets exist (`_k5`) but were not fitted.

## Skin (both assets)
- u 0.17, v 0.36, face texture 121, body texture 8, roughness 1.10.
- Accents: nose and cheeks redness 0.3 saturation 0.45; forehead redness 0.25 saturation 0.3 lightness 0.55; ears, chin 0.4; under-eye 0.4.
- The control that removed the red: ACCENT REDNESS (nose, cheeks). Redness 0 turns the nose green-grey.
- Textures 95, 110, 130, 140 are smoother and read younger. 121 kept. The orange forehead spots are in texture 121; the forehead accent only softens them. Freckles mask is NONE (not the cause).
- Body/neck still a little warmer than the face.

## Open points (not decided)
- Face still longer and more oval than frame A; eyes still larger and more open. Grace is not the cause (R2B shows the same).
- Next try: a bigger lid term (0.3-0.4 cm), a narrower eye aperture term, more lower-face shortening (8 %).
- Bruise: not started in this round.

## Round 2 (R3 series), 2026-11-23 — sheet MariaElder_round2.jpg

- Best asset: `/Game/MetaHumans/Src/MariaElder_R3F` (saved). Target `MariaElder_R3F_target` (elder_targets_r3.py, variant F: C terms + calm forehead 80 iterations). Skin: face texture 51, body texture 8, u 0.17, v 0.48, roughness 1.1. Hair WI_Hair_S_BobLayered (Melanin 0.08, Whiteness 1.0, Lightness 0.92), brows WI_Eyebrows_M_Thin.
- Route: a deformed target head mesh plus vertex fit is nearest. The fit follows the target within ~0.2 cm, so the target is the limit. Blends cannot reach frame A.
- Age controls: face texture index is the main lever. 51 = best (fine lines, crepey cheeks, even tone). 121 = orange/red patches. 47/50/53 too wrinkled; 10/30/49/58 young. Roughness 0.9-1.15: no visible change.
- Neck smudge under the jaw: baked into the synthesized face texture. Not light, AO, body texture or geometry. Only fix: painted skin texture_overrides. Export of synthesized textures with TextureExporterPNG CRASHED the editor — do not retry.
- Hands: body texture 8 gives forearm crepe only. No control for age spots or veins. Body tone is peach-pink against a yellow-olive face.
- Close views: studio.SHOTS and studio.head_point patched in memory (close_face 50 cm fov 40; close_hand aim (9,36,80), offset (55,30,0), fov 45).
- Hospital light skipped: a map change means a second assembly, and the scalp groom then does not show.
- Hair needs: place first, grooms, save, test capture, wait ~45 s, wake_hair() in its OWN call, then capture.

Note (2026-11-23): `MariaElder_round2.jpg` now holds the round 3 (R3F) sheet. The older round 2 sheet was replaced in that file.
