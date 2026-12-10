"""Build Neda-vs-draft comparison sheets. Read-only on sources; writes only into targets/."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local")
MIRO = ROOT / "reference" / "miro"
DR = ROOT / "characters" / "drafts"
OUT = ROOT / "characters" / "targets"
TMP = OUT / "_tmp"
FONT = r"C:\Windows\Fonts\arialbd.ttf"
FONT_R = r"C:\Windows\Fonts\arial.ttf"
BG = (40, 40, 40)
FG = (240, 240, 240)
ACC = (255, 210, 120)

PAD = 12


def font(sz, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_R, sz)


def crop_with_margin(img, box, m=20):
    a, b, c, d = box
    W, H = img.size
    return img.crop((max(0, a - m), max(0, b - m), min(W, c + m), min(H, d + m)))


# Neda crops (front views; boxes from non-white bounding boxes on the 2528x1696 sheets)
def neda_crops():
    c = {}
    c["Maria_Elderly"] = crop_with_margin(Image.open(MIRO / "2D_sheet_Maria.png").convert("RGB"), (46, 102, 622, 1644))
    c["David"] = crop_with_margin(Image.open(MIRO / "2D_sheet_David.png").convert("RGB"), (86, 86, 609, 1639))
    c["Gardener"] = crop_with_margin(Image.open(MIRO / "2D_sheet_Gardener.png").convert("RGB"), (64, 83, 601, 1624))
    photo = Image.open(MIRO / "2D_photo_Maria_Enzo.png").convert("RGB")
    c["Maria_40"] = photo.crop((740, 420, 1300, 1600))
    c["Enzo"] = photo.crop((1160, 260, 1840, 1600))
    for k, v in c.items():
        v.save(TMP / f"neda_{k}.png")
    return c


def fit_h(img, h):
    w = round(img.width * h / img.height)
    return img.resize((w, h), Image.LANCZOS)


def fit_box(img, w, h, bg=BG):
    s = min(w / img.width, h / img.height)
    im = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
    canvas = Image.new("RGB", (w, h), bg)
    canvas.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return canvas


def strip(title, panels, out, h=1000):
    """panels: list of (label, PIL image). Same height, label under each."""
    f_t, f_l = font(44), font(30)
    ims = [(lab, fit_h(im, h)) for lab, im in panels]
    W = sum(im.width for _, im in ims) + PAD * (len(ims) + 1)
    top, lab_h = 80, 90
    H = top + h + lab_h + PAD
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 18), title, font=f_t, fill=ACC)
    x = PAD
    for lab, im in ims:
        sheet.paste(im, (x, top))
        lines = lab.split("\n")
        for i, ln in enumerate(lines):
            d.text((x + 6, top + h + 8 + i * 36), ln, font=f_l if i == 0 else font(26, False), fill=FG)
        x += im.width + PAD
    sheet.save(out, quality=88)
    print("wrote", out, sheet.size)


def load(p):
    return Image.open(DR / p).convert("RGB")


def main():
    n = neda_crops()
    strip("Maria (elderly, ~82): Neda design vs drafts G and F",
          [("NEDA 2D (front)", n["Maria_Elderly"]),
           ("Draft G bust", load("Maria/Maria_G_front_bust.png")),
           ("Draft G body", load("Maria/Maria_G_front_body.png")),
           ("Draft F bust", load("Maria/Maria_F_front_bust.png")),
           ("Draft F body", load("Maria/Maria_F_front_body.png"))],
          OUT / "Compare_Maria_Elderly.jpg")
    strip("Maria (~40, photo / backyard): Neda photo vs drafts D and B",
          [("NEDA photo crop", n["Maria_40"]),
           ("Draft 40-D bust", load("Maria40/Maria40_D_front_bust.png")),
           ("Draft 40-D body", load("Maria40/Maria40_D_front_body.png")),
           ("Draft 40-B bust", load("Maria40/Maria40_B_front_bust.png")),
           ("Draft 40-B body", load("Maria40/Maria40_B_front_body.png"))],
          OUT / "Compare_Maria_40.jpg")
    strip("Enzo (~40, photo + VP2 overlay): Neda photo vs draft B",
          [("NEDA photo crop", n["Enzo"]),
           ("Draft Enzo B bust", load("Enzo/Enzo_B_front_bust.png")),
           ("Draft Enzo B body", load("Enzo/Enzo_B_front_body.png"))],
          OUT / "Compare_Enzo.jpg")
    strip("David (support worker, early 30s): Neda design vs draft C",
          [("NEDA 2D (front)", n["David"]),
           ("Draft David C bust", load("David/David_C_front_bust.png")),
           ("Draft David C body", load("David/David_C_front_body.png"))],
          OUT / "Compare_David.jpg")
    strip("Gardener (60s-70s, far, through glass): Neda design vs draft B",
          [("NEDA 2D (front)", n["Gardener"]),
           ("Draft Gardener B bust", load("Gardener/Gardener_B_front_bust.png")),
           ("Draft Gardener B body", load("Gardener/Gardener_B_front_body.png"))],
          OUT / "Compare_Gardener.jpg")

    # Overview: 5 columns, Neda on top, best draft bust below. ~2400 px wide.
    cols = [("Maria elderly", n["Maria_Elderly"], "Maria/Maria_G_front_bust.png", "draft G"),
            ("Maria ~40", n["Maria_40"], "Maria40/Maria40_D_front_bust.png", "draft 40-D"),
            ("Enzo", n["Enzo"], "Enzo/Enzo_B_front_bust.png", "draft B"),
            ("David", n["David"], "David/David_C_front_bust.png", "draft C"),
            ("Gardener", n["Gardener"], "Gardener/Gardener_B_front_bust.png", "draft B")]
    cw, ih, head, lab = 470, 620, 90, 64
    W = PAD + len(cols) * (cw + PAD)
    H = head + ih + lab + ih + lab + PAD
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    for i, (name, nimg, dp, dl) in enumerate(cols):
        x = PAD + i * (cw + PAD)
        d.text((x + 6, 20), name, font=font(52), fill=ACC)
        sheet.paste(fit_box(nimg, cw, ih, (235, 235, 235)), (x, head))
        d.text((x + 6, head + ih + 10), "NEDA design", font=font(40), fill=FG)
        y2 = head + ih + lab
        sheet.paste(fit_box(load(dp), cw, ih), (x, y2))
        d.text((x + 6, y2 + ih + 10), "MetaHuman " + dl, font=font(40), fill=FG)
    sheet.save(OUT / "Overview_compare.jpg", quality=88)
    print("wrote overview", sheet.size)


if __name__ == "__main__":
    main()
