"""setfocus.py pid fx fy [pid fx fy ...]: change focus points in variants_focus.txt (adds the line if missing)."""
import sys
lines = open("variants_focus.txt").read().splitlines()
args = sys.argv[1:]
for i in range(0, len(args), 3):
    pid, fx, fy = args[i:i+3]
    new = f"{pid} {float(fx):.2f} {float(fy):.2f}"
    for k, l in enumerate(lines):
        if l.split() and l.split()[0] == pid:
            rest = l.split(None, 3)[3:]  # keep a caption override
            lines[k] = new + (" " + rest[0] if rest else ""); break
    else:
        lines.append(new)
open("variants_focus.txt", "w").write("\n".join(lines) + "\n")
