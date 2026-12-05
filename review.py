"""Contact sheets for picking focus points on variant photos.
  review.py sheets [start] [count]   gridded thumbnails of img/v/*.jpg (in plan order) -> sheets/v_<n>.jpg, 12 per sheet
  review.py crops  [start] [count]   the 6x opening crop of each reviewed variant (variants_focus.txt) -> sheets/vc_<n>.jpg"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 15)
big = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 17)
plan = [p["pid"] for p in json.load(open("variants_plan.json"))]
credits = json.load(open("variants_credits.json"))
pids = [p for p in plan if p in credits and os.path.exists(f"img/v/{p}.jpg")]
mode = sys.argv[1]
if mode == "pending":  # photos on disk that have no focus point yet
    done = {l.split()[0] for l in open("variants_focus.txt") if l.strip() and not l.startswith("#")} if os.path.exists("variants_focus.txt") else set()
    pids = [p for p in pids if p not in done]; mode = "sheets"
start = int(sys.argv[2]) if len(sys.argv) > 2 else 0; count = int(sys.argv[3]) if len(sys.argv) > 3 else len(pids)
os.makedirs("sheets", exist_ok=True)
W = 420
if mode == "sheets":
    sel = pids[start:start + count]
    for s in range(0, len(sel), 12):
        tiles = []
        for k, pid in enumerate(sel[s:s + 12]):
            im = Image.open(f"img/v/{pid}.jpg"); t = im.resize((W, round(im.height * W / im.width)))
            d = ImageDraw.Draw(t)
            for i in range(1, 10):
                x = t.width * i / 10; y = t.height * i / 10
                d.line([(x, 0), (x, t.height)], fill=(255, 0, 255), width=1)
                d.line([(0, y), (t.width, y)], fill=(255, 0, 255), width=1)
                d.text((x + 2, 1), str(i), fill=(255, 255, 0), font=font)
                d.text((2, y + 1), str(i), fill=(0, 255, 255), font=font)
            d.rectangle([0, t.height - 22, W, t.height], fill=(0, 0, 0))
            d.text((4, t.height - 21), f"{start + s + k}  {pid}", fill="white", font=big)
            tiles.append(t)
        H = max(t.height for t in tiles); cols = 3
        sheet = Image.new("RGB", (cols * W, math.ceil(len(tiles) / cols) * H), (40, 40, 40))
        for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * W, (i // cols) * H))
        sheet.save(f"sheets/v_{(start + s) // 12:03d}.jpg", quality=82)
        print(f"sheets/v_{(start + s) // 12:03d}.jpg", start + s, "-", start + s + len(tiles) - 1)
else:
    focus = {}
    for line in open("variants_focus.txt"):
        line = line.split("#")[0].split()
        if line: focus[line[0]] = (float(line[1]), float(line[2]))
    sel = [p for p in pids if p in focus][start:start + count]
    for s in range(0, len(sel), 24):
        tiles = []
        for pid in sel[s:s + 24]:
            im = Image.open(f"img/v/{pid}.jpg"); Wi, Hi = im.size; w = 1 / 6; fx, fy = focus[pid]
            cl = lambda v: min(max(v, w / 2), 1 - w / 2)
            x0 = (cl(fx) - w / 2) * Wi; y0 = (cl(fy) - w / 2) * Hi
            t = im.crop((int(x0), int(y0), int(x0 + Wi * w), int(y0 + Hi * w))).resize((300, round(300 * Hi / Wi)))
            d = ImageDraw.Draw(t); d.rectangle([0, 0, 300, 20], fill=(0, 0, 0)); d.text((4, 2), pid, fill="white", font=font)
            tiles.append(t.crop((0, 0, 300, 190)))
        sheet = Image.new("RGB", (6 * 300, math.ceil(len(tiles) / 6) * 190), (30, 30, 30))
        for i, t in enumerate(tiles): sheet.paste(t, ((i % 6) * 300, (i // 6) * 190))
        sheet.save(f"sheets/vc_{(start + s) // 24:03d}.jpg", quality=80)
        print(f"sheets/vc_{(start + s) // 24:03d}.jpg", len(tiles))
