# G16 compose: v15 (left) vs v16 (right) sheets, panels >= 500 px; armpit sheets (test2).
import sys
from PIL import Image, ImageDraw
O = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/g16_garments/"
PW = int(sys.argv[1]) if len(sys.argv) > 1 else 700


def pair(names, out, title):
    ims = [[Image.open(O + "%s_%s.png" % (t, n)).convert("RGB") for t in ("v15", "v16")] for n in names]
    rows = []
    for (a, b), n in zip(ims, names):
        sc = PW / a.width
        a = a.resize((PW, int(a.height * sc))); b = b.resize((PW, int(b.height * sc)))
        rows.append((a, b, n))
    H = sum(r[0].height for r in rows) + 30
    out_im = Image.new("RGB", (PW * 2, H), (40, 40, 40)); d = ImageDraw.Draw(out_im)
    y = 30
    for a, b, n in rows:
        out_im.paste(a, (0, y)); out_im.paste(b, (PW, y))
        d.text((6, y + 6), "v15 " + n, fill=(255, 255, 0)); d.text((PW + 6, y + 6), "v16 " + n, fill=(255, 255, 0))
        y += a.height
    d.text((6, 8), title, fill=(255, 255, 255))
    out_im.save(O + out)


pair(["test_torso_left"], "g16_cmp_test_torso_left.png", "G16 test pose: torso left. v15 left, v16 right")
pair(["test_torso_back_rake", "test_torso_back"], "g16_cmp_test_back.png", "G16 test pose: back (raking light, flat). v15 left, v16 right")
pair(["test2_torso_left"], "g16_cmp_test2_torso_left.png", "G16 test pose 2 (P16 v3n): torso left")
pair(["test2_torso_back_rake", "test2_torso_back"], "g16_cmp_test2_back.png", "G16 test pose 2 (P16 v3n): back (raking, flat)")
pair(["rest_torso_tq"], "g16_cmp_rest_torso_tq.png", "G16 rest: torso three-quarter")
pair(["test_legs_back_rake", "test_legs_back"], "g16_cmp_test_legs_back.png", "G16 test pose: legs back (raking, flat)")
pair(["rest_legs_left"], "g16_cmp_rest_legs_left.png", "G16 rest: legs left")
pair(["test2_legs_left"], "g16_cmp_test2_legs_left.png", "G16 test pose 2: legs left")
pair(["rest_torso_back_rake"], "g16_cmp_rest_back.png", "G16 rest: back (raking)")
for s in "lr":
    pair(["test2_pit_%s_side" % s, "test2_pit_%s_back" % s, "test2_pit_%s_front" % s], "g16_armpit_%s.png" % s.upper(),
         "G16 test pose 2: %s armpit (side / back-oblique / front-oblique). v15 left, v16 right. Body = skin colour" % ("left" if s == "l" else "right"))
print("G16 COMPOSE DONE")
