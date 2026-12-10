# The gardener — look target

Comparison image: `Compare_Gardener.jpg` (Neda front view | draft Gardener B bust, body).
Tags as in `..\Character_Fact_Sheets.md`. **ASSUMPTION** marks my reading.

## 1. Who

- A gardener who works the garden beds outside Maria's window. Minor character, no lines. [SV2]
- "Older"; no age number; ethnicity not given in any source. [REC, ONB]
- His job in the story: he makes Maria think of Enzo ("The gardener outside her window appears to remind her of Enzo" — Angela). She says "...that's him...". [COMMENTS, LINES M02]

## 2. Where and when on screen

- **Far, through the window glass**, in the garden beds; "haloed in light" in Maria's view; VP2: "the photo and gardener are sharp, the rest of the room is blurred". Short work loop (digging, kneeling, watering). [STORY, SV2]
- Distance: about 6-15 m (ASSUMPTION from the room layout); face is a few dozen pixels on the headset. **The silhouette, hat, apron and posture carry him; the face does not.**

## 3. Look target (MetaHuman-buildable words)

- **Age read:** 60-70 (Neda). ASSUMPTION: about 65.
- **Ethnicity read:** ASSUMPTION — European, weathered; Neda draws a ruddy European face. Note: he must remind Maria of Enzo, so a Mediterranean read would help the story; it is a team choice.
- **Face:** weathered, lined, kind; straight nose; deep-set eyes.
- **Skin:** ruddy, sun-weathered, light-medium.
- **Hair:** grey, short at the sides; top hidden by the hat. Receding (REC) is fine under the hat.
- **Facial hair:** **short, trimmed** full grey-white beard and moustache (Neda). REC: "full grey beard". Both say full; Neda says short.
- **Build:** 172 cm. Neda: lean-average, straight. REC/SPEC: "stockier practical build", Fat 0.55. Conflict.
- **Clothing (Neda):**
  - Wide-brim khaki canvas bush hat with a band.
  - Blue-grey chambray work shirt, sleeves rolled to the forearm, white undershirt at the neck.
  - Tan canvas bib apron, leather neck strap, chest pocket with a pen, three lower tool pockets with tools, dirt marks.
  - Grey-brown suede work gloves.
  - Khaki-grey work trousers.
  - Brown leather lace-up work boots.
  - ONB agrees: "hat, apron, gloves and outdoor clothing".

## 4. Neda gives vs the realistic version must add or change

| Neda gives | Realistic version must add / change |
|---|---|
| Full outfit with hat, apron, gloves | All of it is the read at distance — clothing is the priority, not the face |
| Neutral stand | A work loop that reads at 10 m (kneel, dig, water with a hose — the hose links to Enzo's garden) |
| Detailed face | Face can be low-detail; LOD and performance matter more (PICO) |

## 5. Open conflicts and missing facts

1. **Build** — stocky (REC, SPEC Fat 0.55) vs lean-average (NEDA). ASSUMPTION: average, Fat about 0.35 — reads "practical" in workwear without a belly.
2. **Beard length** — "full" (REC) vs short trimmed full (NEDA); SPEC uses `WI_Beard_L_Full` (long). ASSUMPTION: short trimmed full beard.
3. **Age and ethnicity** — not in any text source.
4. **Does he need to be a MetaHuman at all?** At 10 m through glass, a lighter skeletal mesh (or a MetaHuman at a low LOD) may be enough — a performance decision for PICO.

## 6. Gap list (most important first)

Nearest draft: **Gardener B**. The head is usable as a start (age and ruddiness are right); the rest is not.

1. **No hat, apron, gloves or workwear** — at his distance this is almost the whole read.
2. **Beard too long and scraggly** (`WI_Beard_L_Full`); target short trimmed full beard.
3. **Body reads stocky with a belly**; Neda is lean-average.
4. **Body skin bright orange** — reads even at distance in sunlight.
5. Bald top with wild curly sides — hidden by the hat, so low priority.
6. Iris nearly black; frown — not readable at distance, lowest priority.

## 7. Build recipe

**Identity:** keep **Gardener B** (Walter 0.45 / Bruce 0.30 / Lorenzo 0.25). It already reads 65-70 European/Mediterranean. Optional: soften the frown (resting expression in animation).

**Skin:** keep face tone (u about 0.45, v about 0.55, ruddy), face_texture_index 11 or current. **Fix body texture/tint so arms match the face.** Roughness 1.1.

**Eyes:** dark brown or grey-blue, set directly; low priority.

**Grooms:** Hair `WI_Hair_S_RecedeMessy` (under the hat; or `WI_Hair_S_HairLoss`), Beard **`WI_Beard_S_Full`** + Moustache **`WI_Mustache_S_Full`**, Eyebrows `WI_Eyebrows_M_Thick`. Colour Melanin 0.3, Whiteness 0.85, Lightness 0.6. Check that the hat does not clip the hair groom; hide hair cards under the hat.

**Body:** Height 172, Fat **0.35** (ASSUMPTION), Muscularity −0.2, Masculine/Feminine −1.3.

**What the tools cannot do:** hat, shirt, apron, gloves, trousers, boots, tools; the work loop.

**Garment plan:**

| Piece | Source |
|---|---|
| Wide-brim canvas hat | Bought or modelled static mesh on a head socket. |
| Chambray work shirt, rolled sleeves + undershirt | Made in MD → Outfit Asset, or bought workwear; cloth sim optional at this distance. |
| Canvas bib apron with pockets, tools, dirt | Made in MD (stiff canvas) or bought "gardener apron"; tools as static meshes. |
| Suede work gloves | Bought or modelled skinned mesh (replaces visible hands). |
| Khaki work trousers | Made in MD or bought. |
| Brown lace-up work boots | Bought skinned mesh. |
| Props: hose, trowel, watering can | Static meshes (the hose echoes Enzo's garden). |
