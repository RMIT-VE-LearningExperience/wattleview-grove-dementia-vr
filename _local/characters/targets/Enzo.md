# Enzo (Maria's husband) — look target

Comparison image: `Compare_Enzo.jpg` (Neda photo crop | draft Enzo B bust, body).
Tags as in `..\Character_Fact_Sheets.md`. **ASSUMPTION** marks my reading.

## 1. Who

- Maria's husband, Italian, "warm Mediterranean colouring"; shared heritage with Maria but not a copy of her features. [REC, ONB]
- He did the garden: tomatoes, basil, the fig tree, the hose. "Enzo does the garden." [SV2]
- Shown at about 40 / "appears in his early 40s" — "not an elderly interpretation". [REC, Miro sticky note, NEDA]
- Alive or dead: not stated. The old board said the husband "passed away" (old cast); the script uses the present tense. Gap.

## 2. Where and when on screen

1. **Wall photograph** with Maria ~40 in the backyard (still render). [STORY, SV2]
2. **VP2 (Maria's eyes): David becomes Enzo in three stages** — (a) "Enzo's colours — a work shirt, grey hair", (b) a stronger blend, (c) "His face resolves fully. It's unmistakably Enzo." He sits close and holds her hand. **Very near: face at about 0.5-0.7 m, hand contact.** [STORY, SV2]
3. Shares **David's body rig and animation** for the cross-fade, so his body values must equal David's. [SPEC, SV2]
- No lines.

## 3. Look target (MetaHuman-buildable words)

- **Age read:** 38-43.
- **Face:** long, lean face; high cheekbones; strong straight nose; strong jaw with a slight cleft feel; thick dark straight-to-low-arched brows; deep-set warm eyes with smile lines; broad, warm smile (in the photo). Clean-shaven with a faint shadow. [NEDA, REC]
- **Ethnicity read:** Southern Italian man. Must not read Latin American or South Asian.
- **Skin:** warm olive, a little sun-tanned (a gardener); even, no red nose.
- **Eyes:** dark brown.
- **Hair:** dark brown to near-black, thick, swept back with a soft front wave and volume on top, short at the sides [NEDA]; "dark swept-back hair" [REC]. VP2 stage (a) says "grey hair" — conflict 1.
- **Build:** 178 cm, lean-average, healthy; narrow waist. Must equal David's body (shared rig).
- **Clothing:**
  - Photo: grey-brown/olive plaid (tartan check) cotton work shirt, sleeves rolled to the elbow, one chest pocket with flap, buttoned, open collar; dark grey-olive high-waist pleated trousers; brown leather belt. [NEDA]
  - VP2: "a work shirt" [STORY] — **ASSUMPTION:** the same plaid work shirt, so the photo and the vision link visually; trousers barely seen (seated, POV).
  - Hands: working hands, short nails; ASSUMPTION wedding ring.

## 4. Neda gives vs the realistic version must add or change

| Neda gives | Realistic version must add / change |
|---|---|
| Smiling stylised 1950s man, plaid shirt | Real early-40s skin, sun detail; a smile that works in a still and a calm warm expression for VP2 |
| Voluminous swept-back hair | A groom with front wave and volume; stock grooms are flatter |
| Lean build | Body must still equal David's (shared rig) — David must be lean-average too |
| One look | A face that cross-fades from David's — topology is shared (MetaHuman), but hair/shirt swap needs a plan (see §7) |

## 5. Open conflicts and missing facts

1. **Hair colour in VP2** — "grey hair" (script stage (a)) vs dark (REC, NEDA, "early 40s" label). **ASSUMPTION:** dark hair; the later sources say about 40. If the team wants grey, it is one groom colour change.
2. **Alive or dead** — affects tone only, not the look.
3. **Body** — shared with David (SPEC Fat 0.15, Musc −0.2). Neda's Enzo and David are both lean-average, so no conflict with Neda.
4. **Photo period** (1950s styling vs 1984) — see `Maria_40.md` conflict 1. Affects shirt/trousers cut and hair.

## 6. Gap list (most important first)

Nearest draft: **Enzo B**. Usable only as a rough start; the face read must change.

1. **Reads 45-50, not about 40**, and tired (Lorenzo's elderly share + Walter).
2. **Ethnicity read is off** — reads Latin American / South Asian (Mateo 0.35 share, Jorge). Target Southern Italian with a long lean face.
3. **Red nose and blotchy cheeks**; body skin orange. Target even warm olive.
4. **Hair too short, tight and flat** (SlickBack). Target: volume and a front wave.
5. **Iris nearly black.** Target dark brown.
6. **Body reads stocky with a belly** in the body view. Target lean-average (and equal to David).
7. **No warmth in the face** — neutral frown; the photo needs a real smile (expression/pose, not identity).
8. No clothing.

## 7. Build recipe

**Identity (untested proposal):**
- Drop Mateo and Walter. Blend: **Orlando 0.35, Lorenzo 0.30, Dominic 0.20, Jorge 0.15**, then **subtract 0.3 × age delta** to remove Lorenzo's age. Render and compare to the Neda crop; raise Orlando if he still reads over 45.
- Fit: `vfit.fit(..., alignment="NONE")` with z-shift if the body changed; `commit_face_state`; `save_asset(only_if_is_dirty=False)`.

**Skin:** u **0.40-0.44**, v **0.38-0.42** (golden-olive, not pink), face_texture_index: try 72-range or 9-range textures that read 40 without a red nose (current 137 gives the red nose — **check**). Roughness 1.0. Body texture 0.

**Eyes:** dark brown, set directly (not from Mateo).

**Makeup:** none.

**Grooms:**
- Hair: test **`WI_Hair_S_Casual`**, **`WI_Hair_S_SlickBack`** (current), `WI_Hair_S_PulledBack`, `WI_Hair_S_SideSweptFringe`. Colour Melanin 0.85-0.9, Whiteness 0, Lightness 0.2. If none gives the front wave and volume: custom groom.
- Eyebrows: `WI_Eyebrows_M_Thick` or `WI_Eyebrows_M_FlatThick`. Beard: `WI_Beard_S_Stubble` at very low density only if a shadow is wanted.

**Body:** Height 178, Fat 0.15, Muscularity −0.2, Masculine/Feminine −1.2 — **identical to David** [SPEC].

**VP2 transformation (technical note, not a look decision):** both characters are MetaHumans on the same body rig, so the face can cross-fade (two meshes with dithered opacity or a material blend). Hair and shirt swap must also fade. Plan with the VP2 effect owner.

**What the tools cannot do:** all clothing; hair volume if stock grooms fail; the smile for the photo (a facial pose); the photo grade.

**Garment plan:**

| Piece | Source |
|---|---|
| Plaid cotton work shirt, sleeves rolled, chest pocket | Made in MD → Outfit Asset (needed live in VP2; must fit David's body rig). Plaid texture from Neda. |
| Dark high-waist pleated trousers | Made in MD (photo only, still) or bought. |
| Brown leather belt | Bought or modelled, static. |
| Wedding ring (optional) | Small static mesh. |
