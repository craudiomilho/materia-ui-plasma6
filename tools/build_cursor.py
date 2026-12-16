#!/usr/bin/env python3
"""Build the Materia-UI XCursor theme from the PSX gloved-hand sprite.

Run on the host (needs Pillow and xcursorgen).
Usage: build_cursor.py <project-root>
"""
import os
import shutil
import subprocess
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist", "icons", "Materia-UI")
TMP = os.path.join(ROOT, "build", "cursor-tmp")
SPRITE = os.path.join(ROOT, "assets", "sprites", "hand.png")

HOTSPOT = (33, 5)  # tip of the pointing glove finger in the 35x22 sprite
SIZES = [1, 2, 3, 4]  # integer scales -> crisp pixels on HiDPI
NAMES = [
    "left_ptr", "default", "arrow", "top_left_arrow", "pointer",
    "pointing_hand", "hand", "hand1", "hand2", "left_pointer",
    "right_ptr",  # harmless alias
]

INDEX_THEME = """[Icon Theme]
Name=Materia-UI
Comment=PSX gloved-hand cursor from materia-ui
Inherits=breeze_cursors,Adwaita
Example=default
"""


def main():
    os.makedirs(os.path.join(DIST, "cursors"), exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    src = Image.open(SPRITE).convert("RGBA")
    w, h = src.size

    lines = []
    for k in SIZES:
        img = src.resize((w * k, h * k), Image.Resampling.NEAREST)
        png = os.path.join(TMP, f"hand-{k}x.png")
        img.save(png)
        size = 24 * k
        lines.append(f"{size} {HOTSPOT[0] * k} {HOTSPOT[1] * k} {png}\n")
    cfg = os.path.join(TMP, "hand.cfg")
    with open(cfg, "w") as fh:
        fh.writelines(lines)

    out_primary = os.path.join(DIST, "cursors", "left_ptr")
    subprocess.run(["xcursorgen", cfg, out_primary], check=True)
    for name in NAMES[1:]:
        target = os.path.join(DIST, "cursors", name)
        if os.path.lexists(target):
            os.remove(target)
        shutil.copyfile(out_primary, target)

    with open(os.path.join(DIST, "index.theme"), "w") as fh:
        fh.write(INDEX_THEME)
    print("cursor theme written to", DIST)


if __name__ == "__main__":
    main()
