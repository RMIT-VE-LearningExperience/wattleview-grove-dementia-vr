# G15: compose g15_before_after.png and slice plots (side silhouette front + back line at the spine) with PIL.
import json
from PIL import Image, ImageDraw
R = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
O = R + "clips/g15_garments/"
S = R + "scripts/v3_scratch/g15/"
rows = ["rest_front", "rest_left", "rest_back", "test_front", "test_left", "test_back"]
im = [Image.open(O + "before_%s.png" % r) for r in rows]
w, h = im[0].size
sc = 520 / h
tw, th = int(w * sc), 520
out = Image.new("RGB", (tw * 6, th * 2 + 30), (40, 40, 40))
d = ImageDraw.Draw(out)
for k, tag in enumerate(("before", "after")):
    for i, r in enumerate(rows):
        a = Image.open(O + "%s_%s.png" % (tag, r)).resize((tw, th))
        out.paste(a, (i * tw, 30 + k * th))
        d.text((i * tw + 6, 30 + k * th + 6), "%s %s" % ("v14/v13" if tag == "before" else "v15", r), fill=(255, 255, 255))
d.text((6, 8), "G15 garments: top = before (blouse/cardigan v14, trousers v13), bottom = v15. Flat colour, ortho.", fill=(255, 255, 255))
out.save(O + "g15_before_after.png")
# torso + legs close-up pairs
for n in ("rest_torso_left", "rest_torso_tq", "rest_legs_back", "rest_legs_left", "test_torso_left", "test_legs_back"):
    a = Image.open(O + "before_%s.png" % n); b = Image.open(O + "after_%s.png" % n)
    c = Image.new("RGB", (a.width * 2, a.height)); c.paste(a, (0, 0)); c.paste(b, (a.width, 0))
    c.resize((c.width // 2, c.height // 2)).save(O + "g15_cmp_%s.png" % n)
# slice plots
B = json.load(open(S + "before.json")); A = json.load(open(S + "after.json"))


def plot(name, series, hs, title, yr=None):
    W, H = 700, 760
    img = Image.new("RGB", (W, H), (250, 250, 250)); g = ImageDraw.Draw(img)
    vals = [v for _, s, _ in series for v in s if v is not None]
    lo, hi = (min(vals) - 1, max(vals) + 1) if yr is None else yr
    X = lambda v: 60 + (v - lo) / (hi - lo) * (W - 90)
    Y = lambda hh: H - 40 - (hh - hs[0]) / (hs[-1] - hs[0]) * (H - 80)
    for hh in range(int(hs[0]), int(hs[-1]) + 1, 5):
        g.line([(60, Y(hh)), (W - 30, Y(hh))], fill=(225, 225, 225)); g.text((8, Y(hh) - 6), "%d" % hh, fill=(80, 80, 80))
    for v in range(int(lo), int(hi) + 1, 2):
        g.line([(X(v), 40), (X(v), H - 40)], fill=(235, 235, 235)); g.text((X(v) - 8, H - 32), "%d" % v, fill=(80, 80, 80))
    for k, (lab, s, col) in enumerate(series):
        pts = [(X(v), Y(hh)) for v, hh in zip(s, hs) if v is not None]
        for p, q in zip(pts, pts[1:]):
            g.line([p, q], fill=col, width=3)
        g.text((70, 46 + 16 * k), lab, fill=col)
    g.text((60, 12), title, fill=(0, 0, 0))
    img.save(O + name)


bl0, bl1 = B["rest_extra"]["back_line"], A["rest_extra"]["back_line"]
plot("g15_slice_backline_rest.png", [("body", bl0["body"], (120, 120, 120)), ("cardigan v14", bl0["cardigan"], (60, 90, 200)),
                                     ("cardigan v15", bl1["cardigan"], (200, 40, 60))], bl0["h"], "Back line at the spine (|x|<1 cm), rest pose. x = y cm (rear +), y = height cm")
pb0, pb1 = B["pose_back_line"], A["pose_back_line"]
plot("g15_slice_backline_test.png", [("body", pb0["body"], (120, 120, 120)), ("cardigan v14", pb0["cardigan"], (60, 90, 200)),
                                     ("cardigan v15", pb1["cardigan"], (200, 40, 60))], pb0["h"], "Back line at the spine, test pose (spine 20 deg). rear +", yr=(-2, 16))
s0, s1 = B["rest_extra"]["side_silhouette"], A["rest_extra"]["side_silhouette"]
neg = lambda s: [None if v is None else -v for v in s]
plot("g15_slice_front_rest.png", [("body", neg(s0["body"]["profile"]), (120, 120, 120)), ("outer v14", neg(s0["outer"]["profile"]), (60, 90, 200)),
                                  ("outer v15", neg(s1["outer"]["profile"]), (200, 40, 60)), ("blouse v15", neg(s1["blouse"]["profile"]), (200, 160, 40))],
     s0["h"], "Front side silhouette (most forward over |x|<15 cm), rest. x = forward cm")
print("G15 COMPOSE DONE")
