from PIL import Image, ImageDraw, ImageFont
D = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/g22_garments/"
F = ImageFont.truetype("arial.ttf", 34)
def lab(im, t):
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = d.textbbox((12, 10), t, font=F); d.rectangle((0, 0, x1 + 12, y1 + 10), fill=(0, 0, 0)); d.text((12, 10), t, font=F, fill=(255, 255, 255)); return im
def row(ims, out):
    W = sum(i.width for i in ims); H = max(i.height for i in ims); S = Image.new("RGB", (W, H), "white"); x = 0
    for i in ims: S.paste(i, (x, 0)); x += i.width
    S.save(D + out)
o = lambda f: Image.open(D + f).convert("RGB")
for v, out in (("front", "cmp_front"), ("q3l", "cmp_q3l"), ("q3r", "cmp_q3r"), ("left", "cmp_left"), ("right", "cmp_right"), ("rake", "rake_front")):
    row([lab(o("r_v%s_f150_%s.png" % (k, v)), "v%s  true f150  %s" % (k, v)) for k in ("17", "21")], "g22_%s.png" % out)
for f in ("f0", "f240"):
    row([lab(o("r_v%s_%s_q3l.png" % (k, f)), "v%s  true %s  q3l" % (k, f)) for k in ("17", "21")], "g22_%s_q3.png" % f)
print("SHEETS DONE")
