"""Generate the Materia-UI Aurorae window decoration (decoration.svg + buttons)."""

import math
import os

from svgkit import (
    SVG, rect, path, circle, g, pixels,
    OUTER, SLOPE, LIGHT, MID, INNER, SHADOW, INK, LABEL, LABEL_HI, MUTED,
    YELLOW, RED, GREEN, HP1, HP2, HP3,
)

# --------------------------------------------------------------------------
# geometry
# --------------------------------------------------------------------------
PAD = 8          # shadow padding around the window frame
B = 5            # visual bevel thickness
TITLE = 30       # titlebar height (must match rc: TitleHeight + edges)
CW = 40          # min center width
CH = 24          # min center height
W = PAD + B + CW + B + PAD          # 66
H = PAD + TITLE + CH + B + PAD       # 75
CHAMFER = 3

BEV_T = [OUTER, LIGHT, LIGHT, MID, INNER]      # outer -> inner, top/left
BEV_B = [OUTER, SLOPE, MID, INNER, SHADOW]     # outer -> inner, bottom/right

SHADOW_STEPS = [0.62, 0.48, 0.35, 0.25, 0.17, 0.11, 0.07, 0.04]

PAL_ACTIVE = {
    "title_l": "#0000b0", "title_r": "#000080",
    "body_a": "#0000a8", "body_m": "#000064", "body_b": "#000020",
    "bev_t": BEV_T, "bev_b": BEV_B,
    "gloss": (INK, 0.12),
    "shadow": 1.0,
}
PAL_INACTIVE = {
    "title_l": "#14163c", "title_r": "#0e1030",
    "body_a": "#0c0e30", "body_m": "#080a20", "body_b": "#040512",
    "bev_t": ["#0c0d12", "#4a4c58", "#54566a", "#3a3c50", "#26283c"],
    "bev_b": ["#0c0d12", "#34364a", "#3a3c50", "#26283c", "#181a2c"],
    "gloss": (INK, 0.05),
    "shadow": 0.75,
}


# --------------------------------------------------------------------------
# shadow helper
# --------------------------------------------------------------------------
def _shadow_alpha(d):
    if d <= 0:
        return 0.0
    return SHADOW_STEPS[min(d - 1, len(SHADOW_STEPS) - 1)]


def _cell_shadow_alpha(gx, gy, pal):
    """Alpha of the drop shadow for the (frame-space) cell (gx, gy)."""
    x0, x1 = PAD, W - PAD
    y0, y1 = PAD, H - PAD
    c = CHAMFER
    if x0 <= gx < x1 and y0 <= gy < y1:
        # chamfer cuts at the four window corners
        cut = ((gx - x0) + (gy - y0) < c or
               (x1 - 1 - gx) + (gy - y0) < c or
               (gx - x0) + (y1 - 1 - gy) < c or
               (x1 - 1 - gx) + (y1 - 1 - gy) < c)
        if not cut:
            return 0.0
        return _shadow_alpha(1) * pal["shadow"]
    dx = 0 if x0 <= gx < x1 else (x0 - gx if gx < x0 else gx - x1 + 1)
    dy = 0 if y0 <= gy < y1 else (y0 - gy if gy < y0 else gy - y1 + 1)
    a = 1.0 - (1.0 - _shadow_alpha(dx)) * (1.0 - _shadow_alpha(dy))
    return a * pal["shadow"]


def _shadow_rects(ox, oy, pw, ph, pal):
    """Emit horizontal runs of shadow pixels for the piece at (ox,oy,pw,ph)."""
    out = []
    for ly in range(ph):
        gy = oy + ly
        run_start = None
        run_alpha = 0.0
        for lx in range(pw + 1):
            a = _cell_shadow_alpha(ox + lx, gy, pal) if lx < pw else 0.0
            a = round(a, 3)
            if a != run_alpha:
                if run_alpha > 0 and run_start is not None:
                    out.append(rect(run_start, ly, lx - run_start, 1, "#000000",
                                    opacity=run_alpha))
                run_start = lx if a > 0 else None
                run_alpha = a
    return "".join(out)


# --------------------------------------------------------------------------
# decoration frame
# --------------------------------------------------------------------------
def _clip(svg, d, content):
    cid = svg.nid("dc")
    svg.add_def(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
    return f'<g clip-path="url(#{cid})">{content}</g>'


def emit_decoration_pieces(svg, prefix, pal):
    x0, x1 = PAD, W - PAD
    y0, y1 = PAD, H - PAD
    tx0, tx1 = x0 + B, x1 - B
    ty0 = y0 + B
    ty1 = y0 + TITLE          # 38
    by0 = y1 - B              # 62
    p = prefix + "-"

    bev_t = pal["bev_t"]
    bev_b = pal["bev_b"]

    # --- top (titlebar) ------------------------------------------------
    ox, oy, pw, ph = tx0, 0, tx1 - tx0, ty1
    c = _shadow_rects(ox, oy, pw, ph, pal)
    # Vertical gradient: the top slice is stretched horizontally by FrameSvg,
    # so a horizontal gradient would show stretch banding on wide windows.
    tc = pal.get("title_c", pal["title_r"])
    grad = svg.lin([(0, pal["title_l"]), (0.45, pal["title_l"]),
                    (1, pal["title_r"])], 0, 0, 0, 1)
    c += rect(0, y0, pw, ph - y0, grad)
    for i, col in enumerate(bev_t):
        c += rect(0, y0 + i, pw, 1, col)
    gc, go = pal["gloss"]
    c += rect(0, y0 + len(bev_t), pw, 1, gc, opacity=go)
    svg.add(g(p + "top", c))

    # --- center (window body) ------------------------------------------
    ox, oy, pw, ph = tx0, ty1, tx1 - tx0, by0 - ty1
    grad = svg.lin([(0, pal["body_a"]), (0.5, pal["body_m"]), (1, pal["body_b"])],
                   0, 0, 1, 1)
    svg.add(g(p + "center", rect(0, 0, pw, ph, grad)))

    # --- left ------------------------------------------------------------
    ox, oy, pw, ph = 0, ty1, tx0, by0 - ty1
    c = _shadow_rects(ox, oy, pw, ph, pal)
    for i, col in enumerate(bev_t):
        c += rect(x0 + i, 0, 1, ph, col)
    svg.add(g(p + "left", c))

    # --- right -----------------------------------------------------------
    ox, oy, pw, ph = tx1, ty1, W - tx1, by0 - ty1
    c = _shadow_rects(ox, oy, pw, ph, pal)
    for i, col in enumerate(bev_b):
        c += rect((x1 - 1 - ox) - i, 0, 1, ph, col)
    svg.add(g(p + "right", c))

    # --- bottom ----------------------------------------------------------
    ox, oy, pw, ph = tx0, by0, tx1 - tx0, H - by0
    c = _shadow_rects(ox, oy, pw, ph, pal)
    body_h = y1 - by0   # 5
    for i, col in enumerate(bev_b):
        c += rect(0, body_h - 1 - i, pw, 1, col)
    svg.add(g(p + "bottom", c))

    # --- topleft corner --------------------------------------------------
    ox, oy = 0, 0
    c = _shadow_rects(ox, oy, tx0, ty1, pal)
    body = ""
    # horizontal top bevel (rows y0..y0+B-1), cols x0..tx0-1
    for i, col in enumerate(bev_t):
        body += rect(x0, y0 + i, tx0 - x0, 1, col)
    # vertical left bevel, rows y0..ty1-1
    for i, col in enumerate(bev_t):
        body += rect(x0 + i, y0, 1, ty1 - y0, col)
    clip = (f"M {x0 + CHAMFER},{y0} H {tx0} V {ty1} H {x0} V {y0 + CHAMFER} Z")
    c += _clip(svg, clip, body)
    svg.add(g(p + "topleft", c))

    # --- topright corner -------------------------------------------------
    ox, oy = tx1, 0
    c = _shadow_rects(ox, oy, W - tx1, ty1, pal)
    body = ""
    # local x: window right edge local = x1 - ox = 5
    lx1 = x1 - ox  # 5
    for i, col in enumerate(bev_t):
        body += rect(lx1 - B, y0 + i, B, 1, col)
    for i, col in enumerate(bev_b):
        body += rect(lx1 - 1 - i, y0, 1, ty1 - y0, col)
    clip = (f"M {lx1 - B},{y0} H {lx1 - CHAMFER} L {lx1},{y0 + CHAMFER} "
            f"V {ty1} H {lx1 - B} Z")
    c += _clip(svg, clip, body)
    svg.add(g(p + "topright", c))

    # --- bottomleft corner ----------------------------------------------
    ox, oy = 0, by0
    c = _shadow_rects(ox, oy, tx0, H - by0, pal)
    lx0 = x0 - ox  # 8, local window left edge
    body_h = y1 - by0  # 5 local rows 0..4 are the bevel
    body = ""
    for i, col in enumerate(bev_b):
        body += rect(lx0, body_h - 1 - i, tx0 - lx0, 1, col)
    for i, col in enumerate(bev_t):
        body += rect(lx0 + i, 0, 1, body_h, col)
    clip = (f"M {lx0},0 H {tx0} V {body_h} H {lx0 + CHAMFER} "
            f"L {lx0},{body_h - CHAMFER} Z")
    c += _clip(svg, clip, body)
    svg.add(g(p + "bottomleft", c))

    # --- bottomright corner ---------------------------------------------
    ox, oy = tx1, by0
    c = _shadow_rects(ox, oy, W - tx1, H - by0, pal)
    lx1 = x1 - ox  # 5
    body_h = y1 - by0  # 5
    body = ""
    for i, col in enumerate(bev_b):
        body += rect(0, body_h - 1 - i, lx1, 1, col)
    for i, col in enumerate(bev_b):
        body += rect(lx1 - 1 - i, 0, 1, body_h, col)
    clip = (f"M 0,0 H {lx1 - CHAMFER} L {lx1},{body_h - CHAMFER} V {body_h} "
            f"H 0 Z")
    c += _clip(svg, clip, body)
    svg.add(g(p + "bottomright", c))

    # --- bottom edge ------------------------------------------------------
    # (already done above as "bottom")


def _emit_hints(svg, prefix):
    p = prefix + "-"
    svg.add(rect(0, 0, 1, PAD + TITLE, "#ff00ff", opacity=0)
            .replace("<rect ", f'<rect id="{p}hint-top-margin" ', 1))
    svg.add(rect(0, 0, 1, PAD + B, "#ff00ff", opacity=0)
            .replace("<rect ", f'<rect id="{p}hint-bottom-margin" ', 1))
    svg.add(rect(0, 0, PAD + B, 1, "#ff00ff", opacity=0)
            .replace("<rect ", f'<rect id="{p}hint-left-margin" ', 1))
    svg.add(rect(0, 0, PAD + B, 1, "#ff00ff", opacity=0)
            .replace("<rect ", f'<rect id="{p}hint-right-margin" ', 1))


def make_decoration(path_):
    svg = SVG(W, H)
    emit_decoration_pieces(svg, "decoration", PAL_ACTIVE)
    emit_decoration_pieces(svg, "decoration-inactive", PAL_INACTIVE)
    _emit_hints(svg, "decoration")
    _emit_hints(svg, "decoration-inactive")

    # maximized decorations (center only)
    gmax = svg.lin([(0, PAL_ACTIVE["body_a"]), (1, PAL_ACTIVE["body_b"])], 0, 0, 1, 1)
    svg.add(g("decoration-maximized-center", rect(0, 0, W, H, gmax)))
    gmaxi = svg.lin([(0, PAL_INACTIVE["body_a"]), (1, PAL_INACTIVE["body_b"])], 0, 0, 1, 1)
    svg.add(g("decoration-maximized-inactive-center", rect(0, 0, W, H, gmaxi)))
    _write(svg, path_)


# --------------------------------------------------------------------------
# buttons
# --------------------------------------------------------------------------
BUTTON_W, BUTTON_H = 26, 20

B_PALETTES = {
    # corners (tl, tr, bl, br), bevel top stack, bevel bottom stack, glyph
    "active": (("#0a1c9c", "#081588", "#061070", "#040a48"),
               [OUTER, LIGHT, INNER], [OUTER, SLOPE, SHADOW], INK),
    "hover": (("#1a4ce0", "#1438c0", "#0a2488", "#06124c"),
              [OUTER, LABEL_HI, INNER], [OUTER, LABEL, SHADOW], LABEL_HI),
    "hover_red": (("#941628", "#6e1020", "#440814", "#20040a"),
                  [OUTER, LABEL_HI, INNER], [OUTER, RED, SHADOW], "#ffffff"),
    "pressed": (("#000060", "#000048", "#000030", "#000018"),
                [OUTER, INNER, SHADOW], [OUTER, MID, LIGHT], INK),
    "pressed_red": (("#440814", "#30060e", "#1c0206", "#0c0102"),
                    [OUTER, INNER, SHADOW], [OUTER, MID, LIGHT], "#ffffff"),
    "inactive": (("#14163c", "#0e1030", "#090b24", "#040512"),
                 [OUTER, "#4a4c58", "#26283c"], [OUTER, "#34364a", "#181a2c"],
                 "#a2a6c4"),
    "deactivated": (("#0c0d1c", "#0a0b16", "#08090f", "#050508"),
                    [OUTER, INNER, SHADOW], [OUTER, INNER, SHADOW], MUTED),
}

# 6x6 pixel glyphs (drawn at 2px scale, 12x12 centred in the 26x20 button)
GLYPHS = {
    "close": [
        "#....#",
        "##..##",
        ".####.",
        ".####.",
        "##..##",
        "#....#",
    ],
    "minimize": [
        "......",
        "......",
        "......",
        "......",
        "......",
        "######",
    ],
    "maximize": [
        "######",
        "#....#",
        "#....#",
        "#....#",
        "#....#",
        "######",
    ],
    "restore": [
        "..####",
        "..#..#",
        "####.#",
        "#..#.#",
        "#..###",
        "#....#",
    ],
    "keepabove": [
        "..##..",
        ".####.",
        "######",
        "..##..",
        "..##..",
        "..##..",
    ],
    "keepbelow": [
        "..##..",
        "..##..",
        "..##..",
        "######",
        ".####.",
        "..##..",
    ],
    "shade": [
        "..##..",
        ".####.",
        "######",
        "......",
        "......",
        "......",
    ],
    "alldesktops": [
        "..##..",
        ".####.",
        "######",
        "######",
        ".####.",
        "..##..",
    ],
    "help": [
        ".####.",
        "##..##",
        "....##",
        "...##.",
        "..##..",
        "..##..",
    ],
}


def make_button(path_, glyph, close=False):
    svg = SVG(BUTTON_W, BUTTON_H)
    gx, gy = 7, 4

    def draw(elem_id, pal_name, glyph_col=None):
        corners, bev_t, bev_b, gcol = B_PALETTES[pal_name]
        tl, tr, bl, br = corners
        if glyph_col:
            gcol = glyph_col
        w, h = BUTTON_W, BUTTON_H
        c = 2
        d = (f"M {c},0 H {w - c} L {w},{c} V {h - c} L {w - c},{h} H {c} "
             f"L 0,{h - c} V {c} Z")
        cid = svg.nid("bclip")
        svg.add_def(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
        grad = svg.lin([(0, tl), (0.55, tr), (1, br)], 0, 0, 1, 1)
        inner = rect(0, 0, w, h, grad)
        for i, col in enumerate(bev_t):
            inner += rect(0, i, w, 1, col)
            inner += rect(i, 0, 1, h, col)
        for i, col in enumerate(bev_b):
            inner += rect(0, h - 1 - i, w, 1, col)
            inner += rect(w - 1 - i, 0, 1, h, col)
        out = f'<g clip-path="url(#{cid})">{inner}</g>'
        grid = GLYPHS[glyph]
        # black drop shadow behind glyph
        out += pixels(grid, gx + 1, gy + 1, 2, {"#": ("#000000", 0.7)})
        out += pixels(grid, gx, gy, 2, {"#": (gcol, None)})
        svg.add(g(elem_id, out))

    hover_pal = "hover_red" if close else "hover"
    pressed_pal = "pressed_red" if close else "pressed"
    draw("active-center", "active")
    draw("hover-center", hover_pal)
    draw("pressed-center", pressed_pal)
    draw("inactive-center", "inactive")
    draw("deactivated-center", "deactivated")
    draw("hover-inactive-center", "inactive", LABEL_HI if not close else "#e8a0a8")
    draw("pressed-inactive-center", "inactive")
    draw("deactivated-inactive-center", "deactivated")
    _write(svg, path_)


# --------------------------------------------------------------------------
# rc + metadata
# --------------------------------------------------------------------------
RC = """[General]
ActiveFocusedTabColor=56,200,232
ActiveTextColor=240,240,244,255
ActiveTextShadowColor=0,0,0,255
ActiveUnfocusedTabColor=56,200,232
Animation=0
InactiveFocusedTabColor=154,158,192
InactiveTextColor=138,142,176,255
InactiveTextShadowColor=0,0,0,255
InactiveUnfocusedTabColor=154,158,192
LeftButtons=M
RightButtons=IAX
Shadow=true
TextShadowOffsetX=1
TextShadowOffsetY=1
TitleAlignment=Left
TitleVerticalAlignment=Center
UseTextShadow=true

[Layout]
BorderBottom=4
BorderLeft=4
BorderRight=4
ButtonHeight=20
ButtonMarginTop=4
ButtonMarginTopMaximized=4
ButtonSpacing=6
ButtonWidth=26
ExplicitButtonSpacer=10
PaddingBottom=8
PaddingLeft=8
PaddingRight=8
PaddingTop=8
TitleBorderLeft=6
TitleBorderRight=6
TitleEdgeBottom=2
TitleEdgeBottomMaximized=0
TitleEdgeLeft=12
TitleEdgeLeftMaximized=10
TitleEdgeRight=10
TitleEdgeRightMaximized=10
TitleEdgeTop=2
TitleEdgeTopMaximized=0
TitleHeight=26
"""

METADATA = """[Desktop Entry]
Name=Materia-UI
Comment=Materia-UI — 1997 PSX FF7 window decoration for Plasma 6
Encoding=UTF-8
Type=Service
X-KDE-ServiceTypes=KDecoration
X-KDE-PluginInfo-Author=Materia-UI
X-KDE-PluginInfo-Email=
X-KDE-PluginInfo-Name=Materia-UI
X-KDE-PluginInfo-Version=1.0.0
X-KDE-PluginInfo-License=MIT
X-KDE-PluginInfo-EnabledByDefault=true
X-KDE-PluginInfo-Category=Aurorae Theme
"""


def make_aurorae_theme(root):
    """root = .../aurorae/themes/Materia-UI"""
    os.makedirs(root, exist_ok=True)
    make_decoration(os.path.join(root, "decoration.svg"))
    for glyph, fname, close in [
        ("close", "close", True),
        ("minimize", "minimize", False),
        ("maximize", "maximize", False),
        ("restore", "restore", False),
        ("keepabove", "keepabove", False),
        ("keepbelow", "keepbelow", False),
        ("alldesktops", "alldesktops", False),
        ("shade", "shade", False),
        ("help", "help", False),
    ]:
        make_button(os.path.join(root, fname + ".svg"), glyph, close=close)
    with open(os.path.join(root, "Materia-UIrc"), "w", encoding="utf-8") as fh:
        fh.write(RC)
    with open(os.path.join(root, "metadata.desktop"), "w", encoding="utf-8") as fh:
        fh.write(METADATA)


def _write(svg, path_):
    os.makedirs(os.path.dirname(path_), exist_ok=True)
    with open(path_, "w", encoding="utf-8") as fh:
        fh.write(svg.render())
