#!/usr/bin/env python3
"""Build the complete Materia-UI Plasma 6 theme into ./dist/

Run on the host (needs rsvg-convert, xcursorgen, Pillow, fontTools for the
optional asset steps; the SVG generation itself is pure stdlib).
"""

import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import theme_plasma  # noqa: E402
import theme_aurorae  # noqa: E402
import theme_misc  # noqa: E402
import build_wallpaper  # noqa: E402
import build_sounds  # noqa: E402

DIST = os.path.join(ROOT, "dist")
THEME_ID = "Materia-UI"


def run(cmd, **kw):
    proc = subprocess.run(cmd, **kw)
    if proc.returncode != 0:
        raise SystemExit(f"command failed: {' '.join(map(str, cmd))}")


def build_fonts():
    fdir = os.path.join(DIST, "fonts", THEME_ID)
    os.makedirs(fdir, exist_ok=True)
    src = os.path.join(ROOT, "assets", "fonts")
    for f in ["Reactor7.ttf", "Silkscreen-Bold.ttf", "PressStart2P-Regular.ttf",
              "OFL.txt", "Reactor7-LICENSE.txt"]:
        shutil.copyfile(os.path.join(src, f), os.path.join(fdir, f))


def make_wallpaper():
    out = os.path.join(DIST, "wallpapers", THEME_ID)
    images = os.path.join(out, "contents", "images")
    os.makedirs(images, exist_ok=True)
    tmpdir = os.path.join(ROOT, "build", "wallpaper")
    os.makedirs(tmpdir, exist_ok=True)
    svg = build_wallpaper.build_svg()
    svg_path = os.path.join(tmpdir, "wallpaper.svg")
    with open(svg_path, "w") as fh:
        fh.write(svg)
    png = os.path.join(images, "3840x2160.png")
    if shutil.which("rsvg-convert"):
        run(["rsvg-convert", "-w", "3840", "-h", "2160", svg_path, "-o", png])
    else:
        print("!! rsvg-convert not found; wallpaper PNG not rendered")
    meta = {
        "KPlugin": {
            "Authors": [{"Name": "Materia-UI"}],
            "Id": THEME_ID,
            "License": "MIT",
            "Name": "Materia-UI (Materia Orbs)",
            "Version": "1.0.0",
        }
    }
    with open(os.path.join(out, "metadata.json"), "w") as fh:
        json.dump(meta, fh, indent=4)
        fh.write("\n")


def main():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)

    print("* metadata / color scheme / look-and-feel defaults")
    theme_misc.build_misc(DIST)

    print("* plasma desktop theme")
    theme_plasma.build_desktop_theme(
        os.path.join(DIST, "plasma", "desktoptheme", THEME_ID))

    print("* aurorae window decoration")
    theme_aurorae.make_aurorae_theme(
        os.path.join(DIST, "aurorae", "themes", THEME_ID))

    print("* fonts")
    build_fonts()

    print("* wallpaper")
    make_wallpaper()

    print("* sound theme")
    build_sounds.build()

    if shutil.which("xcursorgen"):
        print("* cursor theme")
        try:
            run([sys.executable, os.path.join(ROOT, "tools", "build_cursor.py")])
        except Exception as exc:  # pillow missing etc.
            print("!! cursor build skipped:", exc)
    else:
        print("!! xcursorgen not found; cursor theme skipped")

    preview = os.path.join(ROOT, "tools", "make_preview.py")
    if os.path.exists(preview) and shutil.which("rsvg-convert"):
        print("* previews")
        run([sys.executable, preview, ROOT])
    else:
        print("!! preview generator not available/skipped")

    # summary
    total = 0
    count = 0
    for dp, _, fns in os.walk(DIST):
        for f in fns:
            count += 1
            total += os.path.getsize(os.path.join(dp, f))
    print(f"\nBuilt {count} files ({total/1024/1024:.1f} MiB) in {DIST}")


if __name__ == "__main__":
    main()
