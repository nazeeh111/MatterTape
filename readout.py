"""Draw the README figure from the exact lookup table. No rendering services."""
import csv
from pathlib import Path

with Path("builds/exact/decode.csv").open() as src:
    lookup = {r["history"]: r for r in csv.DictReader(src)}
out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="422" viewBox="0 0 1240 422">',
       '<title>Same counts, different order</title>',
       '<desc>ABA and BAA finish at two distinct displacements with different aperture patterns.</desc>',
       '<rect width="1240" height="422" rx="16" fill="#0d2832"/>',
       '<g font-family="monospace" fill="#edf5ef">']


def label(x, y, txt, size=24, fill="#edf5ef", weight=400):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}">{txt}</text>')


label(48, 56, "PRESS ORDER", 22, "#a4c6cb")
label(379, 56, "TAPE TRAVEL  /  mm", 22, "#a4c6cb")
label(786, 56, "SEVEN WINDOWS", 22, "#a4c6cb")
for y, h in [(146, "ABA"), (281, "BAA")]:
    for j, k in enumerate(h):
        x = 46 + j * 91
        c = "#60e1c1" if k == "A" else "#ffb663"
        out.append(f'<rect x="{x}" y="{y-41}" width="72" height="82" rx="8" fill="{c}"/>')
        label(x+22, y+16, k, 46, "#0d2832", 700)
    for j in range(1, 4):
        v = float(lookup[h[:j]]["x"])
        label(378+(j-1)*126, y+9, f"{v:g}", 32)
        if j < 3:
            label(450+(j-1)*126, y+7, "→", 30, "#8daeb4")
    for j, bit in enumerate(lookup[h]["bits"]):
        x = 789+j*59
        tone = "#ecf4ee" if bit == "1" else "#0d2832"
        out.append(f'<rect x="{x}" y="{y-36}" width="40" height="51" rx="3" stroke="#95b7be" stroke-width="2" fill="{tone}"/>')
        label(x+12, y+48, bit, 25)
out.append('<path d="M46 215H1194M46 355H1194" stroke="#3e6169" stroke-width="2"/>')
label(47, 398, "MATTERTAPE    /    MODEL READOUT", 21, "#a4c6cb")
label(782, 398, "FILLED = 1", 21, "#a4c6cb")
out.append('</g></svg>')
Path("builds/exact/readout.svg").write_text("\n".join(out)+"\n")
