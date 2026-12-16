"""Generate the Materia-UI wallpaper SVG (rendered to PNG by build.py/host)."""

import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SPRITES = os.path.join(ROOT, "assets", "sprites", "sprites.json")

W, H = 3840, 2160


def sprite_rects(sprite, x, y, scale, opacity=1.0, tint=None):
    out = []
    grid = sprite["grid"]
    pal = sprite["pal"]
    for ry, row in enumerate(grid):
        rx = 0
        while rx < len(row):
            ch = row[rx]
            if ch == ".":
                rx += 1
                continue
            start = rx
            while rx < len(row) and row[rx] == ch:
                rx += 1
            spec = pal[ch]
            col, _, a = spec.partition("@")
            alpha = (int(a) / 255.0 if a else 1.0) * opacity
            if tint:
                col = tint
            out.append(f'<rect x="{x + start * scale}" y="{y + ry * scale}" '
                       f'width="{(rx - start) * scale}" height="{scale}" '
                       f'fill="{col}" fill-opacity="{alpha:.3f}"/>')
    return "".join(out)


def build_svg():
    with open(SPRITES) as fh:
        sprites = json.load(fh)
    rnd = random.Random(1997)

    defs = f"""
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#060b3a"/>
    <stop offset="0.45" stop-color="#030620"/>
    <stop offset="1" stop-color="#01020a"/>
  </linearGradient>
  <radialGradient id="glowTL" cx="0" cy="0" r="0.9">
    <stop offset="0" stop-color="#0000b0" stop-opacity="0.55"/>
    <stop offset="0.55" stop-color="#000080" stop-opacity="0.16"/>
    <stop offset="1" stop-color="#000020" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowBR" cx="1" cy="1" r="0.85">
    <stop offset="0" stop-color="#000050" stop-opacity="0.5"/>
    <stop offset="1" stop-color="#000020" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="orbGlowC" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#38c8e8" stop-opacity="0.45"/>
    <stop offset="0.35" stop-color="#38c8e8" stop-opacity="0.16"/>
    <stop offset="1" stop-color="#38c8e8" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="orbGlowG" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#5ce46c" stop-opacity="0.4"/>
    <stop offset="0.35" stop-color="#20cc7c" stop-opacity="0.14"/>
    <stop offset="1" stop-color="#20cc7c" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="orbGlowY" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#f0e442" stop-opacity="0.4"/>
    <stop offset="0.35" stop-color="#f0e442" stop-opacity="0.12"/>
    <stop offset="1" stop-color="#f0e442" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="orbGlowR" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#e83838" stop-opacity="0.4"/>
    <stop offset="0.35" stop-color="#e83838" stop-opacity="0.12"/>
    <stop offset="1" stop-color="#e83838" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="orbGlowP" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#a05cff" stop-opacity="0.4"/>
    <stop offset="0.35" stop-color="#a05cff" stop-opacity="0.12"/>
    <stop offset="1" stop-color="#a05cff" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="vignette" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#000000" stop-opacity="0"/>
    <stop offset="0.75" stop-color="#000000" stop-opacity="0"/>
    <stop offset="1" stop-color="#000000" stop-opacity="0.55"/>
  </linearGradient>
</defs>
"""
    body = []
    body.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    body.append(f'<rect width="{W}" height="{H}" fill="url(#glowTL)"/>')
    body.append(f'<rect width="{W}" height="{H}" fill="url(#glowBR)"/>')

    # pixel grid pattern (very subtle)
    step = 96
    grid = []
    for x in range(0, W, step):
        grid.append(f'<rect x="{x}" y="0" width="2" height="{H}" fill="#7cf4ff" fill-opacity="0.025"/>')
    for y in range(0, H, step):
        grid.append(f'<rect x="0" y="{y}" width="{W}" height="2" fill="#7cf4ff" fill-opacity="0.025"/>')
    body.append("".join(grid))

    # pixel stars
    stars = []
    for _ in range(340):
        x = rnd.randrange(0, W, 6)
        y = rnd.randrange(0, H, 6)
        s = rnd.choice([3, 3, 6, 6, 9, 12])
        if rnd.random() < 0.72:
            col = rnd.choice(["#f0f0f4", "#7cf4ff", "#c4ccff"])
        else:
            col = rnd.choice(["#f0e442", "#38c8e8", "#5ce46c"])
        op = rnd.uniform(0.12, 0.55)
        stars.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{col}" fill-opacity="{op:.2f}"/>')
    body.append("".join(stars))

    # five materia orbs arcing across the lower right
    orbs = [
        ("orb-magic", 2060, 1200, 16, "orbGlowC"),
        ("orb-support", 2640, 1440, 20, "orbGlowG"),
        ("orb-command", 3200, 1120, 14, "orbGlowR"),
        ("orb-independent", 2380, 820, 12, "orbGlowP"),
        ("orb-summon", 2980, 700, 18, "orbGlowY"),
    ]
    for name, cx, cy, scale, glow in orbs:
        sp = sprites[name]
        bw, bh = sp["w"] * scale, sp["h"] * scale
        x, y = cx, cy
        body.append(f'<ellipse cx="{x + bw / 2}" cy="{y + bh / 2}" rx="{bw * 2.8}" ry="{bh * 2.8}" fill="url(#{glow})"/>')
        body.append(sprite_rects(sp, x, y, scale, opacity=0.92))

    # big faint ring / compass motif on the left
    ring = []
    cx, cy = 900, 1000
    for r, w, op in [(520, 3, 0.10), (430, 2, 0.08), (300, 2, 0.06)]:
        ring.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#7cf4ff" stroke-width="{w}" stroke-opacity="{op}"/>')
    for i in range(8):
        a = math.radians(i * 45)
        x1, y1 = cx + 300 * math.cos(a), cy + 300 * math.sin(a)
        x2, y2 = cx + 520 * math.cos(a), cy + 520 * math.sin(a)
        ring.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#7cf4ff" stroke-width="2" stroke-opacity="0.07"/>')
    body.append("".join(ring))

    # "NOW LOADING" style window silhouette hint at bottom center: subtle pixel bar
    body.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#vignette)"/>')

    svg = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
           f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
           f'{defs}\n' + "\n".join(body) + "\n</svg>\n")
    return svg


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    svg_path = os.path.join(out_dir, "wallpaper.svg")
    with open(svg_path, "w") as fh:
        fh.write(build_svg())
    print("wrote", svg_path)


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "wallpaper"))
