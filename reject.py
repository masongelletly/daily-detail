"""reject.py pid [pid...]: reject each puzzle's current photo (it goes to variants_skip.txt; the next
fetch_variants.py run picks the next-best photo for that puzzle). reject.py --puzzle pid: drop the puzzle."""
import json, os, sys
credits = json.load(open("variants_credits.json"))
drop = sys.argv[1] == "--puzzle"
with open("variants_skip.txt", "a") as f:
    for pid in sys.argv[2 if drop else 1:]:
        f.write(("pid:" + pid if drop else "file:" + credits[pid]["file"]) + "\n")
        if os.path.exists(f"img/v/{pid}.jpg"): os.remove(f"img/v/{pid}.jpg")
