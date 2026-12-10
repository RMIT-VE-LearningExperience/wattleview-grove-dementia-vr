# David (support worker) — look target

Comparison image: `Compare_David.jpg` (Neda front view | draft David C bust, body).
Tags as in `..\Character_Fact_Sheets.md`. **ASSUMPTION** marks my reading.

## 1. Who

- Support worker at Wattleview Grove — **never "nurse"**; he does not give medication. [SV2, COMMENTS (Angela)]
- Early 30s ("late 20s/early 30s" in STORY). "White male" (1 Sept board), "lighter complexion" (team). [PLAN, REC, STORY]
- Friendly, routine, task-focused, not unkind. He misses the injury, the handover note and the real need; reads her block of the brush "as resistance, not pain". [SV2, COMMENTS]
- Carries the A4 handover sheet in his pocket. [COMMENTS (Angela), HANDOVER]
- Background beyond this: none in the sources.

## 2. Where and when on screen

- **VP1 (his eyes):** only his own hands and forearms — hands must look right from first person (sleeve hem, watch/none, skin match).
- **VP2 (Maria's eyes):** full body and face. Enters, guides her, turns the TV down and off, brings the brush (the brush "too large, too close" in her view), pours water, brushes her hair, sits close, takes her hand, leaves. Very near at the end: face about 0.5-0.7 m. Then he cross-fades into Enzo. [STORY, SV2]
- Lines D01-D09 (warm, casual Australian care-worker speech: "yeah?", "alright?").

## 3. Look target (MetaHuman-buildable words)

- **Age read:** 30-34.
- **Face:** friendly, open, rectangular face with a soft jaw; straight medium nose; kind eyes; slight natural smile at rest. Clean-shaven, light or no shadow. [NEDA, REC]
- **Ethnicity read:** white Australian of Anglo/Northern-European background (ASSUMPTION from "white male", "lighter complexion" and Neda's fair skin).
- **Skin:** fair-light, neutral-warm, slight pink in cheeks; even.
- **Eyes:** Neda: blue-grey/hazel (light). ASSUMPTION: light hazel or blue-grey.
- **Hair:** short, mid-brown (Neda) or "neat dark" (REC): side part, a little volume at the front, tidy sides. Conflict 1.
- **Glasses:** thin rectangular metal frames [NEDA]. ONB: "glasses, badge and final uniform only after body and clothing motion pass" — so planned, later.
- **Build:** 178 cm, average-fit, not heavy. Must equal Enzo's body (shared rig).
- **Clothing (uniform):**
  - Navy short-sleeve polo shirt, 3-button placket, collar, left chest pocket with a pen. [NEDA]
  - White lanyard with a white ID card (blank — centre name/logo unknown). [NEDA]
  - Charcoal/dark-grey flat-front trousers, black belt. [NEDA]
  - Brown leather derby/lace-up shoes. [NEDA] ASSUMPTION: real aged-care staff wear closed non-slip shoes — dark sneakers would also be correct; flag to the RMIT/Angela team.
  - Pocket: folded A4 handover sheet (prop).

## 4. Neda gives vs the realistic version must add or change

| Neda gives | Realistic version must add / change |
|---|---|
| Friendly cartoon worker, navy polo, lanyard, glasses | Real 32-year-old skin, natural hair groom, glasses that sit right in close-up |
| Short brown side-parted hair | Groom choice + colour (mid-brown vs dark) |
| Uniform with no logo | Centre logo/badge text unknown; keep blank or invent a neutral one with the team |
| Standing figure | Short sleeves mean his forearms are on view in VP1 — arm skin and hair must match the face |

## 5. Open conflicts and missing facts

1. **Hair colour** — mid-brown (NEDA) vs "neat dark" (REC). ASSUMPTION: mid-to-dark brown (Melanin about 0.7) — fits both.
2. **Glasses** — yes (NEDA) vs "only after body and clothing motion pass" (ONB). Not a conflict of look, only of timing.
3. **Age** — late 20s/early 30s (STORY) vs early 30s (REC). ASSUMPTION 30-34.
4. Uniform colour, logo, badge text: unknown.
5. Line M10 "Come on then." — CSV gives it to Maria, SV2 reads as David's. Affects voice only.
6. Shoes: Neda brown leather vs real-world non-slip — team check.

## 6. Gap list (most important first)

Nearest draft: **David C**. **Not usable** — wrong ethnicity read; restart the identity.

1. **Ethnicity read is wrong.** Reads Latin American/Mediterranean with tan skin (Mateo 0.25 + Dominic). Target fair white Australian.
2. **Skin too dark and orange**; pink ears and under-eyes. Target fair-light, even.
3. **Hair black and slicked**; target mid-to-dark brown, side part with front volume.
4. **Iris nearly black**; target light hazel or blue-grey.
5. **No friendliness** — heavy brow, stern mouth. Target open, kind face (identity + resting expression).
6. **No glasses, no uniform, no lanyard.**
7. Body slightly heavy in the torso; target average-fit (and equal to Enzo).

## 7. Build recipe

**Identity (untested proposal):** drop Mateo. Blend **Orlando 0.55, Bruce 0.25, Cameron 0.20** (Orlando young European; Bruce adds adult structure; Cameron — **check its read in the editor first**; if it is not European, use Orlando 0.7 / Bruce 0.3). Subtract 0.15 × age delta if Bruce adds age. Fit with `vfit.fit`, `commit_face_state`, `save_asset(only_if_is_dirty=False)`.

**Skin:** u **0.18-0.24** (light), v **0.45-0.50** (neutral-pink), face_texture_index: young-adult texture with a light shadow — test 72 (current; it adds stubble shadow) against cleaner ones. Roughness 1.0. Body texture 0; check forearms vs face (VP1).

**Eyes:** set iris directly to light hazel or blue-grey.

**Makeup:** none.

**Grooms:** Hair **`WI_Hair_S_SideSweptFringe`** or **`WI_Hair_S_Casual`**, or `WI_Hair_S_Clean` (current). Colour Melanin 0.65-0.75, Whiteness 0, Lightness 0.35. Eyebrows `WI_Eyebrows_M_Natural`. Beard none (or `WI_Beard_S_Stubble` very low).

**Body:** Height 178, Fat 0.15, Muscularity −0.2, Masculine/Feminine −1.2 — **identical to Enzo**.

**What the tools cannot do:** uniform, lanyard, ID card, glasses, shoes, pocket sheet.

**Garment plan:**

| Piece | Source |
|---|---|
| Navy short-sleeve polo with placket and chest pocket | Made in MD → Outfit Asset (cloth sim; moves a lot: bending, sitting) or bought polo asset. |
| Pen in pocket | Small static mesh. |
| White lanyard + ID card | Modelled; lanyard as a simple cloth strip or rigid chain on a chest socket. |
| Charcoal flat-front trousers + black belt | Made in MD or bought. Sitting pose must be tested. |
| Brown leather derby shoes (or dark non-slip) | Bought shoe asset, skinned to the foot. |
| Thin rectangular metal glasses | Bought or modelled static mesh on a head socket; check that it does not clip in close-up and in the VP2 cross-fade to Enzo (Enzo has no glasses: fade them out). |
| Folded A4 handover sheet | Prop static mesh. |
