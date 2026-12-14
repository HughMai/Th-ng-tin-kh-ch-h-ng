"""Contact sheet of raws for review: python sheet.py out.jpg <cols> <thumb width> name1 name2 ...
Each raw comes from gen-raw/<name>.png, labelled with its name."""
import os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
out, cols, W, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ims = []
for n in names:
    im = Image.open(os.path.join(HERE, "gen-raw", n + ".png")).convert("RGB")
    im.thumbnail((W, W * 2))
    ims.append(im)
H = max(im.height for im in ims)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W, rows * (H + 24)), "white")
d = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(zip(names, ims)):
    x, y = (i % cols) * W, (i // cols) * (H + 24)
    sheet.paste(im, (x, y + 24))
    d.text((x + 6, y + 6), n, fill="black")
sheet.save(out, quality=82)
print(out, sheet.size)
