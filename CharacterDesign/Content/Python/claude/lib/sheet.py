"""Make contact sheets from the studio captures (system Python with PIL, not the editor).

    python sheet.py <folder> <prefix> [label]

Reads <folder>/<prefix>_<view>.png and writes:
    <prefix>_faces.jpg   front, three-quarter and profile face
    <prefix>_body.jpg    bust, front body and three-quarter body
    <prefix>_sheet.jpg   all six views in one row (for a quick look)
"""
import os
import sys

from PIL import Image, ImageDraw

FACES = ("front_face", "three_quarter_face", "profile_face")
BODY = ("front_bust", "front_body", "three_quarter_body")


def load(folder, prefix, view, height):
    im = Image.open(os.path.join(folder, "{0}_{1}.png".format(prefix, view))).convert("RGB")
    width = int(round(im.width * height / float(im.height)))
    return im.resize((width, height), Image.LANCZOS)


def row(folder, prefix, views, height, label=None):
    ims = [load(folder, prefix, v, height) for v in views]
    sheet = Image.new("RGB", (sum(i.width for i in ims), height), (60, 60, 60))
    x = 0
    for im in ims:
        sheet.paste(im, (x, 0))
        x += im.width
    if label:
        ImageDraw.Draw(sheet).text((12, 10), label, fill=(255, 255, 255))
    return sheet


def main(folder, prefix, label=None):
    label = label or prefix
    row(folder, prefix, FACES, 900, label).save(os.path.join(folder, prefix + "_faces.jpg"), quality=92)
    row(folder, prefix, BODY, 900, label).save(os.path.join(folder, prefix + "_body.jpg"), quality=92)
    row(folder, prefix, FACES + BODY, 600, label).save(os.path.join(folder, prefix + "_sheet.jpg"), quality=90)
    print("sheets written for " + prefix)


if __name__ == "__main__":
    main(*sys.argv[1:4])
