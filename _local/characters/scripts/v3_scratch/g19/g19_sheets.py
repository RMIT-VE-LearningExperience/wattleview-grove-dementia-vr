from PIL import Image, ImageDraw, ImageFont
D = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/g19_garments/"
F = ImageFont.truetype("arial.ttf", 34)
def lab(im, t):
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = d.textbbox((12, 10), t, font=F); d.rectangle((0, 0, x1 + 12, y1 + 10), fill=(0, 0, 0)); d.text((12, 10), t, font=F, fill=(255, 255, 255)); return im
def row(ims, out):
    W = sum(i.width for i in ims); H = max(i.height for i in ims); S = Image.new("RGB", (W, H), "white"); x = 0
    for i in ims: S.paste(i, (x, 0)); x += i.width
    S.save(D + out)
o = lambda f: Image.open(D + f).convert("RGB")
for v in ("front", "q3", "left"):
    row([lab(o("r_v%s_f150_%s.png" % (k, v)), "v%s  true f150  %s" % (k, v)) for k in ("16", "17", "19")], "g19_cmp_%s.png" % v)
for f in ("f0", "f240"):
    row([lab(o("r_v%s_%s_q3.png" % (k, f)), "v%s  true %s  q3" % (k, f)) for k in ("17", "19")], "g19_%s_q3.png" % f)
E = Image.open("C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/e18_proofs/v17_cmp_front.png").convert("RGB")
ed = E.crop((910, 0, 1810, E.height)).resize((int(900 * 1000 / E.height), 1000))
row([lab(o("r_v17_f150_front.png"), "Blender: v17 at true f150"), lab(ed, "Editor: v17 (e18 proof)"), lab(o("r_v18_f150_front.png"), "Blender: v18 at true f150")], "g19_proof_pose.png")
print("SHEETS DONE")
