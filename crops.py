import json, re, math
from PIL import Image, ImageDraw, ImageFont
src = open("site/index.html").read()
P = json.loads(re.search(r"const PUZZLES=(\[.*?\]);", src, re.S).group(1))
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 18)
def crop(p, z):
    im = Image.open("site/" + p["src"]); W, H = im.size; w = 1 / z
    cl = lambda v: min(max(v, w / 2), 1 - w / 2)
    x0 = (cl(p["fx"]) - w / 2) * W; y0 = (cl(p["fy"]) - w / 2) * H
    return im.crop((int(x0), int(y0), int(x0 + W * w), int(y0 + H * w))).resize((300, round(300 * H / W)))
for zoom, name in ((6, "z6"), (4, "z4")):
    tiles = []
    for p in P:
        t = crop(p, zoom); d = ImageDraw.Draw(t); d.rectangle([0, 0, 300, 22], fill=(0, 0, 0)); d.text((4, 2), p["id"], fill="white", font=font); tiles.append(t)
    cols = 6; th = 200
    for k in range(0, len(tiles), 24):
        g = tiles[k:k+24]; rows = math.ceil(len(g) / cols)
        sheet = Image.new("RGB", (cols * 300, rows * th), (30, 30, 30))
        for i, t in enumerate(g): sheet.paste(t.crop((0, 0, 300, th)), ((i % cols) * 300, (i // cols) * th))
        sheet.save(f"sheets/{name}_{k//24}.jpg", quality=82)
