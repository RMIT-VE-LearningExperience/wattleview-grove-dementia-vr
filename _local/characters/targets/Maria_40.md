# Maria at about 40 (master identity, wall photograph) — look target

Comparison image: `Compare_Maria_40.jpg` (Neda photo crop | draft 40-D bust, body | draft 40-B bust, body).
Tags as in `..\Character_Fact_Sheets.md`. **ASSUMPTION** marks my reading.

## 1. Who

- Maria Russo at about 40: the **master identity** — the elderly Maria is made by ageing her forward. [REC]
- Italian / Mediterranean. [REC] Born 1944, so "about 40" = about 1984. [HANDOVER + REC]
- Married to Enzo; their backyard kitchen garden (tomatoes on stakes, basil, fig tree, timber fence, terracotta pots). [SV2, NEDA]

## 2. Where and when on screen

- **The framed wall photograph** in Maria's room: "she and Enzo in a backyard thick with green", warm-lit. In VP2 "the photo and gardener are sharp, the rest of the room is blurred". Maria looks at it at the start and at M02 "...that's him...". [STORY, SV2]
- SV2: the younger version "only needs a 2D photo render". So the deliverable is **one still render** (Maria + Enzo in the backyard), framed as a photo prop. [SV2]
- REC also says she is assembled "for the later memory/story pass" — a possible future live use. Not in the current script.
- No lines. No animation needed for the photo (a held pose: arm linked with Enzo's, smile).

## 3. Look target (MetaHuman-buildable words)

- **Age read:** the story wants about 40 (Enzo "appears in his early 40s" — Miro sticky note). Neda's photo Maria reads 25-35. **ASSUMPTION: build 36-40** — youthful but adult; the photo is a happy memory.
- **Face:** oval face, defined cheekbones, refined prominent straight nose, narrower lower face, full but defined lips, warm open smile in the photo pose. [REC, NEDA]
- **Ethnicity read:** Southern Italian woman. Must not read Latin American, Indigenous or East Asian.
- **Skin:** light warm-olive [REC]; Neda paints her fair with a warm tint. Even tone, healthy, light freckling at most.
- **Eyes:** expressive dark brown [REC, NEDA], almond-shaped, slightly large. Not black.
- **Brows:** dark, full, defined, gently arched (Neda's are strong and groomed).
- **Hair:** very dark brown to black, thick, with volume and curls. Neda: chin-to-jaw length 1950s-style set curls, side part, curls turned under and out. REC: 1980s — open forehead, centre or soft side part, strong crown volume, broad turned-out curls around jaw and shoulders. Both say **thick, curly, voluminous, dark, jaw-length or longer**. Conflict 4 is only the period styling.
- **Makeup (photo):** Neda shows rosy lips and defined brows. ASSUMPTION: light period makeup — soft red-rose lip, light blush. (SPEC says no makeup; that was written for the elderly default.)
- **Build:** 157 cm, slim-average, feminine [SPEC]; Neda: slim waist, soft arms.
- **Clothing (photo):** cream/ivory sleeveless sundress, sweetheart or square neckline, fitted bodice and waist, full gathered skirt to mid-calf, small grey-green leaf/floral print. [NEDA] If the period is moved to the 1980s (REC), the dress must change too — see §5.
- **Accessories:** none drawn. ASSUMPTION: wedding ring (she is married to Enzo); the gold cross could appear here too to link the two ages — team decision.

## 4. Neda gives vs the realistic version must add or change

| Neda gives | Realistic version must add / change |
|---|---|
| Stylised 1950s photo, sepia, painterly | A real photo look: MetaHuman render graded to a period print (sepia/faded colour, grain, vignette), framed |
| Big cartoon eyes, smooth skin | Real adult skin with subtle age detail for ~38; identity must age into the elderly Maria convincingly |
| Curly dark hair, side part | A curly groom with real volume — the hardest part with stock grooms |
| Sundress | Garment for a still image only: can be a one-pose MD drape, no cloth sim needed |

## 5. Open conflicts and missing facts

1. **Photo period** — Neda's photo is styled 1950s (hair, dress, high-waist trousers on Enzo). REC hair is 1980s. Maria ~40 = about 1984. Neda's couple also reads 25-35. **ASSUMPTION:** keep Neda's composition, garden and clothing gist, but make the faces about 38-40; the team must pick 1950s styling (looks like a wedding-era memory) or 1980s (matches the age). Both are valid; this changes hair and dress.
2. **Age** — ~40 (REC, sticky note "early 40s" for Enzo) vs ~30 (Neda's drawing).
3. Is a 3D live Maria ~40 ever needed (memory pass), or only the still? Affects whether the dress needs cloth sim.
4. Missing: her exact hair colour (black vs dark brown), jewellery, makeup intent.

## 6. Gap list (most important first)

Nearest draft: **40-D** (it is the identity that produced elderly G). 40-B is close and pairs with elderly F. **Neither is usable for the photo as-is.**

1. **Ethnicity/face read is wrong.** Both read Latin-American/Indigenous: broad flat nose, wide cheeks, heavy lower face. Target: Southern Italian — refined straight nose, defined cheekbones, narrower jaw.
2. **Hair is flat, lank, straight and centre-parted.** Target: thick, curly, voluminous, side-parted.
3. **Age reads mid-40s (D) / about 40 (B) with tired, blotchy skin.** Target 36-40 with healthy skin.
4. **Skin too dark and orange**, body more orange than face. Target light warm-olive.
5. **Iris nearly black.** Target dark brown.
6. **Brows thin and faint.** Target strong, defined, dark.
7. No clothing (default tee and shorts).

## 7. Build recipe

**Identity (redo; this is the root of both Marias):**
1. Remove Grace from the blend chain (its share is a likely cause of the non-European read; elderly A/B/C were Grace-dominant and read East Asian).
2. New landmark/vertex blend to test: **Jelena 0.40, Celeste 0.35, Vivian 0.25** (Celeste already in M1; Jelena and Vivian in SPEC). **Untested proposal** — render front + 3/4 and compare to the Neda crop before going on. If the nose stays broad, raise Jelena.
3. Optional young-down: subtract 0.2 × age delta if it reads over 40.
4. Fit with `vfit.fit(..., alignment="NONE")` (z-shift fix if the body changes), `commit_face_state`, `save_asset(only_if_is_dirty=False)`. Cache the result vertices as the master (`verts_Maria40_final.json`) — the elderly build starts from it.

**Skin:** u **0.30-0.34**, v **0.40-0.44**, face_texture_index: try **9** (B used it, reads about 40) and younger textures; avoid ones with heavy blotches. Roughness about 1.0. Body texture 0; check arms vs face.

**Eyes:** dark brown iris set directly (not `iris_from: Mateo`).

**Makeup (photo only):** lips: a soft rose/red lip type at low-mid intensity; blush low. Check `MetaHumanCharacterLipsMakeupType` options in the editor.

**Grooms:**
- Hair: **`WI_Hair_M_BobCurly`** (closest built-in to jaw-length dark curls); also test `WI_Hair_M_BobMessy`, `WI_Hair_M_Layered` (current, too flat). Colour: Melanin 0.9, Whiteness 0, Lightness 0.15-0.2. **No built-in groom gives a 1950s set or 1980s big curls** — if BobCurly does not pass, this needs a custom groom.
- Eyebrows: `WI_Eyebrows_M_Full` or `WI_Eyebrows_M_SlightArch` (darker, fuller). Lashes `WI_Eyelashes_L_SlightCurl`.

**Body:** Height 157, Fat 0.3, Muscularity −1.2, Masculine/Feminine 1.3 [SPEC]. Fine for Neda.

**What the tools cannot do:** the dress; a period hair set; the photo look (lighting, grade, grain, frame) — that is a render/comp job: a Movie Render Queue still of Maria + Enzo in a small garden set, then graded in an image editor.

**Garment plan:**

| Piece | Source |
|---|---|
| Cream sleeveless floral sundress (1950s) or 1980s dress if the period changes | Made in MD, posed once for the still (no sim). Print texture from Neda's pattern gist. |
| Wedding ring (optional) | Small static mesh, hand socket. |
