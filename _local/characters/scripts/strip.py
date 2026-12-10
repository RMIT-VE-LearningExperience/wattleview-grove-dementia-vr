"""Comparison strip of single views (system Python with PIL).

    python strip.py <out.jpg> <height> label=path [label=path ...]
"""
import sys

from PIL import Image, ImageDraw


def main(out, height, pairs):
    ims = []
    for pair in pairs:
        label, path = pair.split("=", 1)
        im = Image.open(path).convert("RGB")
        im = im.resize((int(round(im.width * height / float(im.height))), height), Image.LANCZOS)
        ImageDraw.Draw(im).text((8, 8), label, fill=(255, 255, 255))
        ims.append(im)
    sheet = Image.new("RGB", (sum(i.width for i in ims), height))
    x = 0
    for im in ims:
        sheet.paste(im, (x, 0))
        x += im.width
    sheet.save(out, quality=90)
    print("written " + out)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
