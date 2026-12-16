#!/usr/bin/env python3
"""Compose a synthetic 1920x1080 mockup of the Materia-UI Plasma theme.

Run on the host (Pillow + numpy + rsvg-convert).  It uses the real generated
SVG frames (9-sliced from their minimal rendered tiles), the real fonts and
the real palette, so the preview reflects the actual theme.
"""

import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from theme_aurorae import B_PALETTES, GLYPHS  # noqa: E402

DIST = os.path.join(ROOT, "dist")
TMP = os.path.join(ROOT, "build", "preview-tmp")
os.makedirs(TMP, exist_ok=True)

W, H = 1920, 1080
DT = os.path.join(DIST, "plasma", "desktoptheme", "Materia-UI", "widgets")
FD = os.path.join(DIST, "fonts", "Materia-UI")
F_UI = os.path.join(FD, "Reactor7.ttf")
F_PX = os.path.join(FD, "Silkscreen-Bold.ttf")
F_NUM = os.path.join(FD, "PressStart2P-Regular.ttf")

# palette
OUTER = "#101016"
SLOPE = "#7e808a"
LIGHT = "#eceef2"
MID = "#989aa8"
INNER = "#44466c"
SHADOW = "#181a48"
INK = "#f0f0f4"
LABEL = "#38c8e8"
LABEL_HI = "#7cf4ff"
MUTED = "#72748c"
YELLOW = "#f0e442"
RED = "#e83838"
GREEN = "#5ce46c"
HP1, HP2, HP3 = "#2444dc", "#6088f4", "#c4ccff"
MP1, MP2, MP3 = "#20cc7c", "#5cecb0", "#b8fcf4"
WIN_TL, WIN_TR, WIN_BL, WIN_BR = "#0000b0", "#000080", "#000050", "#000020"


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgba(h, a=255):
    return rgb(h) + (a,)


# --------------------------------------------------------------------------
# SVG tile rendering
# --------------------------------------------------------------------------
_tiles_cache = {}


def render_svg(name):
    if name in _tiles_cache:
        return _tiles_cache[name]
    src = os.path.join(DT, name + ".svg")
    dst = os.path.join(TMP, name + ".png")
    subprocess.run(["rsvg-convert", src, "-o", dst], check=True)
    im = Image.open(dst).convert("RGBA")
    _tiles_cache[name] = im
    return im


def tile_rows(name, tw, th, gap, indexes):
    im = render_svg(name)
    out = {}
    for i in indexes:
        y = i * (th + gap)
        out[i] = im.crop((0, y, tw, y + th))
    return out


def stretch9(tile, m, out_w, out_h):
    """9-slice stretch a tile. m = (top, right, bottom, left)."""
    mt, mr, mb, ml = m
    tw, th = tile.size
    out_w, out_h = max(out_w, ml + mr + 1), max(out_h, mt + mb + 1)
    out = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    cw, ch = out_w - ml - mr, out_h - mt - mb

    def paste(x, y, box, size=None):
        region = tile.crop(box)
        if size:
            region = region.resize(size, Image.Resampling.BILINEAR)
        out.paste(region, (x, y))

    # corners (kept pixel crisp)
    out.paste(tile.crop((0, 0, ml, mt)), (0, 0))
    out.paste(tile.crop((tw - mr, 0, tw, mt)), (out_w - mr, 0))
    out.paste(tile.crop((0, th - mb, ml, th)), (0, out_h - mb))
    out.paste(tile.crop((tw - mr, th - mb, tw, th)), (out_w - mr, out_h - mb))
    # edges
    out.paste(tile.crop((ml, 0, tw - mr, mt)).resize((cw, mt), Image.Resampling.BILINEAR), (ml, 0))
    out.paste(tile.crop((ml, th - mb, tw - mr, th)).resize((cw, mb), Image.Resampling.BILINEAR), (ml, out_h - mb))
    out.paste(tile.crop((0, mt, ml, th - mb)).resize((ml, ch), Image.Resampling.BILINEAR), (0, mt))
    out.paste(tile.crop((tw - mr, mt, tw, th - mb)).resize((mr, ch), Image.Resampling.BILINEAR), (out_w - mr, mt))
    # center
    out.paste(tile.crop((ml, mt, tw - mr, th - mb)).resize((cw, ch), Image.Resampling.BICUBIC), (ml, mt))
    return out


# --------------------------------------------------------------------------
# fonts / text
# --------------------------------------------------------------------------
_fonts = {}


def font(kind, size):
    key = (kind, size)
    if key not in _fonts:
        path = {"ui": F_UI, "px": F_PX, "num": F_NUM}[kind]
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def draw_text(draw, xy, s, kind="ui", size=26, fill=INK, anchor="la",
              shadow=(2, 2), shadow_col=(0, 0, 0)):
    f = font(kind, size)
    x, y = xy
    if shadow:
        draw.text((x + shadow[0], y + shadow[1]), s, font=f, fill=shadow_col + (255,), anchor=anchor)
    draw.text((x, y), s, font=f, fill=rgb(fill) + (255,), anchor=anchor)
    return draw.textlength(s, font=f)


def text_w(draw, s, kind="ui", size=26):
    return draw.textlength(s, font=font(kind, size))


# --------------------------------------------------------------------------
# drawing primitives
# --------------------------------------------------------------------------
def vgrad(w, h, top, bottom, mid=None):
    c0, c1 = np.array(rgb(top), float), np.array(rgb(bottom), float)
    t = np.linspace(0, 1, h)[:, None, None]
    if mid:
        cm = np.array(rgb(mid), float)
        arr = np.where(t < 0.45, c0 + (cm - c0) * (t / 0.45), cm + (c1 - cm) * ((t - 0.45) / 0.55))
    else:
        arr = c0 + (c1 - c0) * t
    arr = np.broadcast_to(arr, (h, w, 3)).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def hgrad(w, h, left, right, mid=None):
    c0, c1 = np.array(rgb(left), float), np.array(rgb(right), float)
    t = np.linspace(0, 1, w)[None, :, None]
    if mid:
        cm = np.array(rgb(mid), float)
        arr = np.where(t < 0.55, c0 + (cm - c0) * (t / 0.55), cm + (c1 - cm) * ((t - 0.55) / 0.45))
    else:
        arr = c0 + (c1 - c0) * t
    arr = np.broadcast_to(arr, (h, w, 3)).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def diag_grad(w, h, tl, tr, br):
    yy, xx = np.mgrid[0:h, 0:w]
    t = (xx / max(w - 1, 1) + yy / max(h - 1, 1)) / 2.0
    c0, c1, c2 = np.array(rgb(tl), float), np.array(rgb(tr), float), np.array(rgb(br), float)
    tt = t[..., None]
    arr = np.where(tt < 0.55, c0 + (c1 - c0) * (tt / 0.55), c1 + (c2 - c1) * ((tt - 0.55) / 0.45))
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def pixel_grid(img, grid, x, y, scale, pal):
    d = ImageDraw.Draw(img)
    for ry, row in enumerate(grid):
        for rx, ch in enumerate(row):
            if ch in (".", " "):
                continue
            col, op = pal[ch]
            d.rectangle([x + rx * scale, y + ry * scale,
                         x + (rx + 1) * scale - 1, y + (ry + 1) * scale - 1],
                        fill=rgba(col, int(255 * (op if op is not None else 1.0))))


def bevel_box(img, x, y, w, h, corners, bev_t, bev_b, chamfer=2):
    tl, tr, bl, br = corners
    grad = diag_grad(w, h, tl, tr, br)
    d = ImageDraw.Draw(grad)
    for i, col in enumerate(bev_t):
        d.rectangle([0, i, w - 1, i], fill=rgb(col))
        d.rectangle([i, 0, i, h - 1], fill=rgb(col))
    for i, col in enumerate(bev_b):
        d.rectangle([0, h - 1 - i, w - 1, h - 1 - i], fill=rgb(col))
        d.rectangle([w - 1 - i, 0, w - 1 - i, h - 1], fill=rgb(col))
    # chamfer corners
    mask = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(mask)
    c = chamfer
    for (pts) in [
        [(0, 0), (c, 0), (0, c)],
        [(w - 1, 0), (w - 1, c), (w - 1 - c, 0)],
        [(0, h - 1), (c, h - 1), (0, h - 1 - c)],
        [(w - 1, h - 1), (w - 1 - c, h - 1), (w - 1, h - 1 - c)],
    ]:
        md.polygon(pts, fill=0)
    img.paste(grad, (x, y), mask)


def deco_button(img, x, y, kind, pal_name, w=26, h=20):
    corners, bev_t, bev_b, gcol = B_PALETTES[pal_name]
    bevel_box(img, x, y, w, h, corners, bev_t, bev_b, chamfer=2)
    grid = GLYPHS[kind]
    gw = len(grid[0]) * 2
    gx = x + (w - gw) // 2
    gy = y + (h - len(grid) * 2) // 2
    pixel_grid(img, grid, gx + 1, gy + 1, 2, {"#": ("#000000", 0.7)})
    pixel_grid(img, grid, gx, gy, 2, {"#": (gcol, None)})


# --------------------------------------------------------------------------
# cached tiles
# --------------------------------------------------------------------------
BG_TILE = None
TOOLTIP_TILE = None
BTN = None
LINEEDIT = None
LISTITEM = None
MENUBARITEM = None
TASKS = None
PANEL = None
CHECK = None
ORBS = None
SPRITES = None


def init_tiles():
    global BG_TILE, TOOLTIP_TILE, BTN, LINEEDIT, LISTITEM, MENUBARITEM, TASKS, PANEL, CHECK, SPRITES
    BG_TILE = render_svg("background").crop((0, 0, 80, 80))
    TOOLTIP_TILE = render_svg("tooltip").crop((0, 0, 64, 64))
    BTN = tile_rows("button", 48, 36, 3, [0, 2, 4, 6])
    LINEEDIT = tile_rows("lineedit", 48, 36, 3, [0, 1, 2])
    LISTITEM = tile_rows("listitem", 64, 34, 3, [0, 1, 2, 3])
    MENUBARITEM = tile_rows("menubaritem", 44, 28, 3, [0, 1, 2])
    TASKS = tile_rows("tasks", 72, 44, 3, [0, 1, 2, 3, 4, 5])
    PANEL = tile_rows("panel-background", 88, 64, 3, [0, 2])
    CHECK = render_svg("checkmarks").crop((0, 0, 20, 20))
    with open(os.path.join(ROOT, "assets", "sprites", "sprites.json")) as fh:
        SPRITES = json.load(fh)


def draw_sprite(img, name, x, y, scale):
    sp = SPRITES[name]
    d = ImageDraw.Draw(img)
    for ry, row in enumerate(sp["grid"]):
        rx = 0
        while rx < len(row):
            ch = row[rx]
            if ch == ".":
                rx += 1
                continue
            start = rx
            while rx < len(row) and row[rx] == ch:
                rx += 1
            spec = sp["pal"][ch]
            col, _, a = spec.partition("@")
            alpha = int(a) if a else 255
            d.rectangle([x + start * scale, y + ry * scale,
                         x + rx * scale - 1, y + (ry + 1) * scale - 1],
                        fill=rgba(col, alpha))


# --------------------------------------------------------------------------
# widgets
# --------------------------------------------------------------------------
def draw_window(img, x, y, w, h, title, buttons=("minimize", "maximize", "close"),
                close_hover=False, title_color=INK):
    bg = stretch9(BG_TILE, (7, 7, 7, 7), w, h)
    img.alpha_composite(bg, (x, y))
    # titlebar strip inside the bevel
    strip_h = 25
    strip = vgrad(w - 10, strip_h, "#0000b8", "#000060", mid="#000090")
    img.alpha_composite(strip, (x + 5, y + 5))
    # subtle bottom line of titlebar
    d = ImageDraw.Draw(img)
    d.line([(x + 5, y + 5 + strip_h), (x + w - 6, y + 5 + strip_h)], fill=rgb(SHADOW))
    # title text
    draw_text(d, (x + 19, y + 16), title, "ui", 26, title_color, anchor="lm", shadow=(1, 1))
    # buttons
    bx = x + w - 5 - 10 - 26
    for kind in reversed(buttons):
        if kind == "close" and close_hover:
            deco_button(img, bx, y + 7, kind, "hover_red")
        elif kind == "maximize":
            deco_button(img, bx, y + 7, kind, "active")
        else:
            deco_button(img, bx, y + 7, kind, "active")
        bx -= 26 + 6
    return y + 5 + strip_h  # y of content start


def draw_panel(img):
    py = H - 46
    panel = stretch9(PANEL[0], (5, 5, 5, 5), W, 46)
    img.alpha_composite(panel, (0, py))
    d = ImageDraw.Draw(img)
    # launcher button
    b = stretch9(BTN[2], (4, 4, 4, 4), 148, 34)
    img.alpha_composite(b, (12, py + 6))
    draw_text(d, (86, py + 23), "Início", "ui", 24, INK, anchor="mm", shadow=(1, 1))
    # small diamond icon
    draw_diamond(d, 34, py + 16, LABEL_HI, 14)

    # task buttons
    x = 176
    tasks = [
        ("Dolphin — Projetos", 2, INK, 236),
        ("Konsole", 1, INK, 150),
        ("GIMP", 0, INK, 120),
        ("Firefox", 3, MUTED, 150),
        ("Música", 3, MUTED, 130),
    ]
    for label, row, col, w in tasks:
        m = (5, 5, 5, 5) if row in (1, 2) else (4, 4, 4, 4)
        t = stretch9(TASKS[row], m, w, 34)
        img.alpha_composite(t, (x, py + 6))
        draw_text(d, (x + w // 2, py + 23), label, "ui", 22, col, anchor="mm", shadow=(1, 1))
        x += w + 8
    # tray: orbs as system icons + clock
    cx = W - 24
    draw_text(d, (cx, py + 15), "22:47", "ui", 26, LABEL_HI, anchor="rm", shadow=(1, 1))
    draw_text(d, (cx, py + 33), "qua, 16/12", "ui", 16, INK, anchor="rm", shadow=(1, 1))
    for i, orb in enumerate(["orb-support", "orb-magic", "orb-command", "orb-summon"]):
        draw_sprite(img, orb, W - 150 - i * 30, py + 16, 1)
    d = ImageDraw.Draw(img)


def draw_diamond(d, x, y, col, size=12, outline=OUTER):
    r = (size - 1) / 2.0
    for i in range(size):
        wrow = size - int(abs(i - r) * 2.4)
        if wrow <= 0:
            continue
        d.rectangle([x + (size - wrow) // 2, y + i, x + (size + wrow) // 2 - 1, y + i],
                    fill=rgb(col))


def draw_folder_icon(d, x, y):
    d.rectangle([x + 1, y + 1, x + 17, y + 12], fill=rgb(OUTER))
    d.rectangle([x + 2, y + 2, x + 8, y + 4], fill=rgb(YELLOW))
    d.rectangle([x + 2, y + 4, x + 16, y + 11], fill=rgb(YELLOW))
    d.rectangle([x + 2, y + 10, x + 16, y + 11], fill=rgb("#b89a10"))
    d.rectangle([x + 3, y + 5, x + 15, y + 5], fill=rgb("#fff7a0"))


def draw_file_icon(d, x, y, col=LABEL, accent=LABEL_HI):
    d.rectangle([x + 2, y, x + 12, y + 15], fill=rgb(OUTER))
    d.rectangle([x + 3, y + 1, x + 11, y + 14], fill=rgb(col))
    d.rectangle([x + 4, y + 4, x + 10, y + 5], fill=rgb(accent))
    d.rectangle([x + 4, y + 7, x + 10, y + 8], fill=rgb(accent))
    d.rectangle([x + 4, y + 10, x + 8, y + 11], fill=rgb(accent))
    d.rectangle([x + 9, y + 1, x + 11, y + 4], fill=rgb(OUTER))


def draw_gauge(img, x, y, w, h, colors, label=None, value=None, label_w=40):
    d = ImageDraw.Draw(img)
    if label:
        draw_text(d, (x, y + h // 2), label, "px", 15, LABEL, anchor="lm", shadow=(1, 1))
        vx = x + w
        draw_text(d, (vx, y + h // 2), value, "ui", 22, INK, anchor="rm", shadow=(1, 1))
    gx0 = x + label_w
    gw = w - label_w - (0 if not value else 0)
    # frame: outer dark, light top/left, slope bottom/right
    d.rectangle([gx0, y, gx0 + gw - 1, y + h - 1], fill=rgb(OUTER))
    d.rectangle([gx0 + 1, y + 1, gx0 + gw - 2, y + 2], fill=rgb(LIGHT))
    d.rectangle([gx0 + 1, y + 1, gx0 + 2, y + h - 2], fill=rgb(LIGHT))
    d.rectangle([gx0 + 1, y + h - 2, gx0 + gw - 2, y + h - 2], fill=rgb(SLOPE))
    d.rectangle([gx0 + gw - 2, y + 1, gx0 + gw - 2, y + h - 2], fill=rgb(SLOPE))
    d.rectangle([gx0 + 2, y + 2, gx0 + gw - 3, y + h - 3], fill=rgb(INNER))
    d.rectangle([gx0 + 3, y + 3, gx0 + gw - 4, y + h - 4], fill=rgb("#15173a"))
    fill_w = max(4, gw - 6) if value is None else int((gw - 6) * 0.82)
    grad = hgrad(gw - 6, max(1, h - 6), colors[0], colors[2], mid=colors[1])
    img.paste(grad.resize((fill_w, max(1, h - 6))), (gx0 + 3, y + 3))


def draw_field(img, x, y, w, h, text, state=0, text_col=INK):
    tile = LINEEDIT[state]
    f = stretch9(tile, (4, 4, 4, 4), w, h)
    img.alpha_composite(f, (x, y))
    d = ImageDraw.Draw(img)
    draw_text(d, (x + 12, y + h // 2), text, "ui", 22, text_col, anchor="lm", shadow=(1, 1))


def draw_button(img, x, y, w, h, label, state=0, text_col=INK):
    tile = BTN[state]  # 0 normal, 2 hover, 4 pressed, 6 focus
    b = stretch9(tile, (4, 4, 4, 4), w, h)
    img.alpha_composite(b, (x, y))
    d = ImageDraw.Draw(img)
    draw_text(d, (x + w // 2, y + h // 2), label, "ui", 24, text_col, anchor="mm", shadow=(1, 1))


# --------------------------------------------------------------------------
# main composition
# --------------------------------------------------------------------------
def main():
    init_tiles()
    wall = Image.open(os.path.join(DIST, "wallpapers", "Materia-UI", "contents",
                                   "images", "3840x2160.png")).convert("RGBA")
    img = wall.resize((W, H), Image.Resampling.LANCZOS)

    # ---------------- main window (Dolphin) ----------------
    wx, wy, ww, wh = 86, 64, 1000, 630
    cy = draw_window(img, wx, wy, ww, wh, "Dolphin — materia-ui-plasma6",
                     close_hover=True)
    d = ImageDraw.Draw(img)
    # menu bar
    menu_y = cy + 6
    mx = wx + 16
    for item in ["Arquivo", "Editar", "Exibir", "Navegar", "Ferramentas", "Ajuda"]:
        tw = text_w(d, item, "ui", 22)
        if item == "Exibir":
            hov = stretch9(MENUBARITEM[1], (3, 3, 3, 3), int(tw) + 20, 26)
            img.alpha_composite(hov, (mx - 8, menu_y - 2))
            d = ImageDraw.Draw(img)
        draw_text(d, (mx + 4, menu_y + 11), item, "ui", 22, INK, anchor="lm", shadow=(1, 1))
        mx += int(tw) + 26
    # separator
    d.line([(wx + 10, cy + 34), (wx + ww - 11, cy + 34)], fill=rgb(INNER))
    # toolbar
    ty = cy + 44
    for i, direction in enumerate(["left", "right", "up"]):
        b = stretch9(BTN[0 if i != 1 else 2], (4, 4, 4, 4), 40, 34)
        img.alpha_composite(b, (wx + 16 + i * 46, ty))
        dd = ImageDraw.Draw(img)
        colc = LABEL_HI if i == 1 else INK
        for k in range(5):
            half = k if direction == "up" else 4 - k
            if direction == "left":
                dd.rectangle([wx + 16 + i * 46 + 30 - k * 2, ty + 9 + k, wx + 16 + i * 46 + 30 - k * 2 + 1, ty + 9 + k], fill=rgb(colc))
                dd.rectangle([wx + 16 + i * 46 + 30 - k * 2, ty + 25 - k, wx + 16 + i * 46 + 30 - k * 2 + 1, ty + 25 - k], fill=rgb(colc))
            elif direction == "right":
                dd.rectangle([wx + 16 + i * 46 + 10 + k * 2, ty + 9 + k, wx + 16 + i * 46 + 10 + k * 2 + 1, ty + 9 + k], fill=rgb(colc))
                dd.rectangle([wx + 16 + i * 46 + 10 + k * 2, ty + 25 - k, wx + 16 + i * 46 + 10 + k * 2 + 1, ty + 25 - k], fill=rgb(colc))
        if direction == "up":
            for k in range(5):
                dd.rectangle([wx + 16 + i * 46 + 20 - k * 2, ty + 13 + k, wx + 16 + i * 46 + 20 + k * 2 + 1, ty + 13 + k], fill=rgb(colc))
    d = ImageDraw.Draw(img)
    draw_field(img, wx + 166, ty, 580, 34, "/home/user/Projetos/materia-ui-plasma6/", state=0)
    draw_field(img, wx + ww - 236, ty, 220, 34, "Buscar", state=1, text_col=MUTED)
    d = ImageDraw.Draw(img)

    # sidebar
    sx, sy, sw, sh = wx + 16, ty + 46, 214, wh - 140
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=rgb("#040726"), outline=rgb(INNER))
    d.rectangle([sx + 1, sy + 1, sx + sw - 1, sy + 1], fill=rgb(SHADOW))
    entries = ["Início", "Documentos", "Downloads", "Imagens", "Música", "Projetos", "Lixeira"]
    for i, e in enumerate(entries):
        ey = sy + 8 + i * 36
        if e == "Projetos":
            hov = stretch9(LISTITEM[1], (3, 3, 3, 7), sw - 8, 34)
            img.alpha_composite(hov, (sx + 4, ey))
            d = ImageDraw.Draw(img)
        draw_text(d, (sx + 22, ey + 17), e, "ui", 23, INK, anchor="lm", shadow=(1, 1))

    # file list
    fx = sx + sw + 12
    fw = wx + ww - 16 - fx
    d.rectangle([fx, sy, fx + fw, sy + sh], fill=rgb("#03061f"), outline=rgb(INNER))
    d.rectangle([fx + 1, sy + 1, fx + fw - 1, sy + 1], fill=rgb(SHADOW))
    d = ImageDraw.Draw(img)
    draw_text(d, (fx + 16, sy + 16), "Nome", "ui", 22, LABEL, anchor="lm", shadow=(1, 1))
    draw_text(d, (fx + fw - 220, sy + 16), "Tamanho", "ui", 22, LABEL, anchor="lm", shadow=(1, 1))
    draw_text(d, (fx + fw - 100, sy + 16), "Tipo", "ui", 22, LABEL, anchor="lm", shadow=(1, 1))
    d.line([(fx + 8, sy + 32), (fx + fw - 9, sy + 32)], fill=rgb(INNER))
    rows = [
        ("materia-ui-plasma6", "—", "Pasta", "folder", True),
        ("Materia-UI", "—", "Pasta", "folder", False),
        ("README.md", "8,4 kB", "Markdown", "file", False),
        ("build.py", "6,1 kB", "Script Python", "script", False),
        ("install.sh", "2,7 kB", "Script Shell", "script", False),
        ("preview.png", "412 kB", "Imagem PNG", "file", False),
        ("Materia-UIrc", "898 B", "Configuração", "file", False),
    ]
    ry = sy + 40
    for name, size, typ, icon, selected in rows:
        if selected:
            sr = stretch9(LISTITEM[1], (3, 3, 3, 7), fw - 12, 36)
            img.alpha_composite(sr, (fx + 6, ry))
            d = ImageDraw.Draw(img)
        ix = fx + 20
        if icon == "folder":
            draw_folder_icon(d, ix, ry + 10)
        elif icon == "script":
            draw_file_icon(d, ix, ry + 9, col=GREEN, accent="#c8ffd0")
        else:
            draw_file_icon(d, ix, ry + 9)
        draw_text(d, (ix + 30, ry + 19), name, "ui", 23, INK, anchor="lm", shadow=(1, 1))
        draw_text(d, (fx + fw - 220, ry + 19), size, "ui", 22, INK if selected else MUTED, anchor="lm", shadow=(1, 1))
        draw_text(d, (fx + fw - 100, ry + 19), typ, "ui", 22, INK if selected else MUTED, anchor="lm", shadow=(1, 1))
        ry += 38

    # status bar of the main window
    d = ImageDraw.Draw(img)
    st_y = wy + wh - 30
    d.line([(wx + 10, st_y - 6), (wx + ww - 11, st_y - 6)], fill=rgb(INNER))
    draw_text(d, (wx + 18, st_y + 8), "7 itens, 1 selecionado (412 kB)", "ui", 21, MUTED, anchor="lm", shadow=(1, 1))
    draw_text(d, (wx + ww - 18, st_y + 8), "Materia-UI", "ui", 21, LABEL, anchor="rm", shadow=(1, 1))

    # ---------------- dialog window ----------------
    dx, dy, dw, dh = 1118, 92, 700, 330
    cdy = draw_window(img, dx, dy, dw, dh, "Salvar configuração")
    d = ImageDraw.Draw(img)
    draw_text(d, (dx + 26, cdy + 28), "Aplicar o tema Materia-UI?", "ui", 32, INK, anchor="lm", shadow=(2, 2))
    draw_text(d, (dx + 26, cdy + 66), "Janelas, painéis, fontes e cursor serão atualizados.", "ui", 23, LABEL_HI, anchor="lm", shadow=(1, 1))
    # checkbox
    img.alpha_composite(CHECK.crop((0, 0, 18, 18)), (dx + 26, cdy + 92))
    d = ImageDraw.Draw(img)
    draw_text(d, (dx + 52, cdy + 101), "Lembrar minha escolha", "ui", 23, INK, anchor="lm", shadow=(1, 1))
    draw_field(img, dx + 26, cdy + 128, 420, 36, "materia-ui", state=2)
    d = ImageDraw.Draw(img)
    draw_button(img, dx + dw - 5 - 22 - 140 - 16 - 140, cdy + 190, 140, 38, "Cancelar", state=0)
    draw_button(img, dx + dw - 5 - 22 - 140, cdy + 190, 140, 38, "Aplicar", state=6)
    d = ImageDraw.Draw(img)

    # ---------------- FF7 party / status window ----------------
    px, py, pw, ph = 1118, 458, 700, 236
    draw_window(img, px, py, pw, ph, "EQUIPE", buttons=())
    d = ImageDraw.Draw(img)
    y0 = py + 42
    draw_text(d, (px + 28, y0 + 10), "Cloud", "ui", 30, INK, anchor="lm", shadow=(2, 2))
    draw_text(d, (px + 130, y0 + 12), "LV 99", "px", 14, YELLOW, anchor="lm", shadow=(1, 1))
    draw_text(d, (px + pw - 30, y0 + 10), "EXP 9999999", "ui", 21, MUTED, anchor="rm", shadow=(1, 1))
    # gauges
    gy = y0 + 34
    draw_text(d, (px + 28, gy + 8), "HP", "px", 15, LABEL, anchor="lm", shadow=(1, 1))
    draw_gauge(img, px + 28, gy, 380, 18, (HP1, HP2, HP3), label=None, value=None, label_w=0)
    d = ImageDraw.Draw(img)
    draw_text(d, (px + 420, gy + 9), "9999/9999", "ui", 24, INK, anchor="lm", shadow=(1, 1))
    draw_text(d, (px + 560, gy + 9), "ATB", "px", 13, LABEL_HI, anchor="lm", shadow=(1, 1))
    # ATB bar
    d.rectangle([px + 612, gy + 2, px + 672, gy + 15], fill=rgb(OUTER))
    d.rectangle([px + 614, gy + 4, px + 670, gy + 13], fill=rgb(LABEL_HI))
    d.rectangle([px + 614, gy + 4, px + 670, gy + 6], fill=rgb("#d8fbff"))

    gy2 = gy + 30
    draw_text(d, (px + 28, gy2 + 8), "MP", "px", 15, LABEL, anchor="lm", shadow=(1, 1))
    draw_gauge(img, px + 28, gy2, 380, 18, (MP1, MP2, MP3), label=None, value=None, label_w=0)
    d = ImageDraw.Draw(img)
    draw_text(d, (px + 420, gy2 + 9), "410/410", "ui", 24, INK, anchor="lm", shadow=(1, 1))
    # materia orbs
    orbs = ["orb-magic", "orb-support", "orb-command", "orb-independent", "orb-summon"]
    ox = px + 32
    oy = gy2 + 38
    for i, orb in enumerate(orbs):
        # slot box
        d.rectangle([ox - 6, oy - 4, ox + 32, oy + 32], fill=rgb("#04082a"), outline=rgb(INNER))
        d.rectangle([ox - 5, oy - 3, ox + 31, oy - 3], fill=rgb(SHADOW))
        draw_sprite(img, orb, ox, oy, 2)
        ox += 52
    d = ImageDraw.Draw(img)
    draw_text(d, (px + pw - 30, oy + 16), "MATERIA", "px", 15, LABEL, anchor="rm", shadow=(1, 1))

    # ---------------- tooltip ----------------
    tx, tyy, tw, th = 760, 760, 356, 62
    tip = stretch9(TOOLTIP_TILE, (5, 5, 5, 5), tw, th)
    img.alpha_composite(tip, (tx, tyy))
    d = ImageDraw.Draw(img)
    draw_text(d, (tx + 20, tyy + th // 2), "Dica: use o tema em Aparência", "ui", 23, INK, anchor="lm", shadow=(1, 1))
    draw_diamond(d, tx + tw - 34, tyy + th // 2 - 8, YELLOW, 16)

    # ---------------- desktop panel ----------------
    draw_panel(img)

    # ---------------- outputs ----------------
    prev_dir = os.path.join(DIST, "plasma", "look-and-feel", "Materia-UI",
                            "contents", "previews")
    os.makedirs(prev_dir, exist_ok=True)
    full = img.convert("RGB")
    full.save(os.path.join(prev_dir, "fullscreenpreview.jpg"), quality=92)
    prev = full.resize((1024, 576), Image.Resampling.LANCZOS)
    prev.save(os.path.join(prev_dir, "preview.png"))
    # copy for the repo README
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    full.save(os.path.join(ROOT, "docs", "preview.png"))
    prev.save(os.path.join(ROOT, "docs", "preview-small.png"))
    print("previews written to", prev_dir)


if __name__ == "__main__":
    main()
