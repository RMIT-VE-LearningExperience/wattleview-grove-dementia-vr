# Character targets — overview (2026-11-23)

Built from the script (Story V2), the doc comments, the handover sheet, the Miro export and Neda's 2D designs — not from the team recipe file. Neda's designs give the gist; the targets below are the realistic version. Details, sources, gap lists and build recipes are in each file:
`Maria_Elderly.md`, `Maria_40.md`, `Enzo.md`, `David.md`, `Gardener.md`, `Others.md`.
Images: `Overview_compare.jpg` (Neda above draft, all characters) and `Compare_<Name>.jpg` (Neda next to the best drafts, bust and body).

## Problems shared by every draft

- **Iris nearly black on all drafts** — the team spec copies the iris from Mateo for every character. Set iris colours directly.
- **Body skin more orange than the face** on all drafts — hands and forearms are seen close in both POVs, so this must be fixed.
- **No clothing on any draft.** UE 5.7 MetaHuman Character ships only one garment (`WI_DefaultGarment`, white tee + shorts). Checked on disk: no other outfit, shoe, hat, glasses or jewellery item. Every garment is a made (Marvelous Designer → Outfit Asset) or bought asset.
- **Stock grooms are flat.** Neda's hair for Maria (both ages) and Enzo has volume, curl or a front wave that no built-in groom matches exactly; best candidates are named in each file, custom grooms are the fallback.
- All drafts are desktop renders; nothing is checked on the PICO yet.

## Characters

**Maria Russo, elderly (main character).** 82, Italian-born, in aged care with moderate Alzheimer's, osteoporosis, a fall 2 days ago. On screen in both POVs; close (brush, hand holding); in VP2 her own hands and cuffs carry the character.
Look: soft, round-oval Southern Italian face aged 80-85, light warm skin, dark brown eyes, silver-white set hair with volume swept back; 154 cm, average-slim with a stoop.
Clothes: cream (faint floral) blouse, dusty-rose button cardigan, dark straight trousers, mauve slippers, small gold cross. A subtle 2-day bruise above the wrist, "only visible on a second look".
Largest gaps (draft G): reads 65-70 not 82 and too gaunt; blotchy pink face and orange body; hair too short and flat.

**Maria at about 40 (master identity, wall photo).** Needed as one still render (the framed backyard photo with Enzo) and as the root that the elderly Maria is aged from.
Look: Southern Italian woman about 36-40; oval face, defined cheekbones, refined straight nose, strong dark brows, dark brown eyes, light warm-olive skin; thick dark curly hair with volume, side part.
Clothes (photo): cream sleeveless floral sundress, fitted waist, full skirt.
Largest gaps (draft 40-D): face reads Latin American/Indigenous (broad nose, wide lower face), not Italian; hair flat, lank, straight; skin too dark/orange and tired.

**Enzo (husband).** Italian, did the garden. In the photo and in VP2, where David turns into him, close, holding her hand. Shares David's body rig.
Look: about 40; long lean face, strong nose, thick dark brows, warm olive skin, broad smile; dark hair swept back with a front wave; 178 cm lean-average.
Clothes: grey-brown plaid work shirt with rolled sleeves; dark pleated trousers, brown belt (photo).
Largest gaps (draft B): reads 45-50 and Latin American/South Asian (Mateo share); red nose, orange body; hair short and flat, body stocky.

**David (support worker).** Early 30s, white Australian, friendly and task-focused; never a nurse. VP1 is his eyes (hands and forearms); full body in VP2; close at the end.
Look: open, kind rectangular face; fair skin; light hazel/blue-grey eyes; short mid-to-dark brown side-parted hair; thin rectangular metal glasses; 178 cm average-fit.
Clothes: navy short-sleeve polo with pocket and pen, white lanyard and ID card, charcoal trousers, black belt, brown leather shoes.
Largest gaps (draft C): wrong ethnicity read (Latin/Mediterranean, tan) — restart; black slicked hair; no glasses or uniform.

**The gardener (minor).** Older man in the garden beds, far away through the glass, "haloed in light"; he reminds Maria of Enzo. No lines.
Look: about 65, weathered ruddy face, short trimmed grey-white full beard and moustache, grey hair under the hat; 172 cm, lean-average.
Clothes: wide-brim canvas hat, blue-grey chambray shirt with rolled sleeves, tan canvas bib apron with tools, suede gloves, khaki trousers, brown boots.
Largest gaps (draft B): no hat/apron/gloves/workwear (the whole read at distance); beard long and scraggly; body stocky with a belly and orange.

**Others.** The man on the TV morning news is the only other person on screen — a video on the TV, not a MetaHuman. Antonio, Maria's mother and the other residents are text only. See `Others.md`.

## Open questions (sources that conflict)

1. Injured arm: RIGHT (script all places, CAUSEd, Neda's 22 Oct comment) vs LEFT (Neda's 2D sheet, user's memory). Best-supported reading: right.
2. Injury type: subtle bruise (user decision, script "second look") vs bandage (Neda sheet, REC "cast" accessory).
3. Maria's blouse: plain cream (onboarding) vs floral cream (Neda).
4. Elderly hair: short flat crop (team spec, team MH sheet) vs fuller set swept back (Neda).
5. Elderly body: fuller, Fat 0.75 (team spec) vs average-slim with stoop (Neda).
6. Photo period and age: 1950s styling, couple about 30 (Neda) vs about 40, so about 1984, 1980s hair (REC, "early 40s" note, DOB 1944).
7. Enzo in VP2: "work shirt, grey hair" (script) vs dark hair, about 40 (REC, Neda, Miro note).
8. Is Enzo dead? Old board says "passed away"; the script uses the present tense.
9. David's hair: mid-brown (Neda) vs "neat dark" (REC). Glasses now (Neda) vs after the motion pass (onboarding).
10. David's uniform colour, logo and badge text: no source. Shoes: brown leather (Neda) vs real-world non-slip — check with the care advisers.
11. Gardener build: stocky (REC, team spec) vs lean-average (Neda). Beard: full (REC), long (spec groom) vs short trimmed (Neda). Age and ethnicity: no source.
12. Line M10 "Come on then.": Maria (CSV) vs David (Story V2).
13. TV news man: should he also look like Enzo to Maria? The script places him at the same moment.

## Proposed build order

1. **Maria ~40 identity** (face only, no clothes) — it is the root of both Marias. Sign off the face against Neda's photo crop first.
2. **Maria elderly** — age the signed-off ~40 face forward; skin, iris, groom tests; then her outfit in Marvelous Designer and a bruise test on the PICO. Highest screen time and closest views.
3. **David** — new identity (fair, white Australian); shared body rig with Enzo set here; uniform in MD; glasses and badge after the cloth-motion pass (onboarding rule).
4. **Enzo** — on David's body values; identity, plaid shirt (live, on David's rig); plan the VP2 cross-fade.
5. **Photo still** — Maria ~40 + Enzo in a small garden set, rendered and graded as a print.
6. **Gardener** — keep draft B head, fix beard and body, all workwear; low LOD for distance.
7. **TV clip** — a generic news video texture.

Clothing work (Marvelous Designer or bought assets) can start in parallel after step 1, from Neda's sheets, because no garment depends on the final faces.
