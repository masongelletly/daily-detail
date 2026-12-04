import glob, os, math
from PIL import Image, ImageDraw, ImageFont, ImageOps
os.makedirs("img", exist_ok=True); os.makedirs("sheets", exist_ok=True)
files = sorted(glob.glob("src/*.jpg"))
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
thumbs = []
for f in files:
    cid = os.path.basename(f)[:-4]
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    if im.width > 2000: im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
    im.save(f"img/{cid}.jpg", quality=80, optimize=True, progressive=True)
    t = im.resize((640, round(im.height * 640 / im.width)))
    d = ImageDraw.Draw(t)
    for i in range(1, 10):
        x = t.width * i / 10; y = t.height * i / 10
        d.line([(x, 0), (x, t.height)], fill=(255, 0, 255), width=1)
        d.line([(0, y), (t.width, y)], fill=(255, 0, 255), width=1)
        d.text((x + 2, 2), str(i), fill=(255, 255, 0), font=font)
        d.text((2, y + 2), str(i), fill=(0, 255, 255), font=font)
    d.rectangle([0, t.height - 30, 640, t.height], fill=(0, 0, 0))
    d.text((6, t.height - 28), cid, fill=(255, 255, 255), font=font)
    thumbs.append(t)
for s in range(math.ceil(len(thumbs) / 6)):
    group = thumbs[s*6:(s+1)*6]
    H = max(t.height for t in group)
    sheet = Image.new("RGB", (1280, H * 3), (40, 40, 40))
    for i, t in enumerate(group):
        sheet.paste(t, ((i % 2) * 640, (i // 2) * H))
    sheet.save(f"sheets/s{s}.jpg", quality=85)
print(len(files))
