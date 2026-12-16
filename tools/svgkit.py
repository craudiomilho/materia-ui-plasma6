"""Tiny SVG toolkit for generating the Materia-UI Plasma 6 theme.

Stdlib only.  The look is copied from @bruceblay/materia-ui (the 1997 PSX
Final Fantasy VII window system): 4-corner navy gradients wrapped in a chunky
silver bevel, cyan labels, HP-blue selections and yellow/red/green accents.
"""

# --------------------------------------------------------------------------
# Palette (tokens.css from materia-ui)
# --------------------------------------------------------------------------
GROUND = "#000000"
WIN_TL = "#0000b0"
WIN_TR = "#000080"
WIN_BL = "#000050"
WIN_BR = "#000020"

OUTER = "#101016"    # outermost dark stroke
SLOPE = "#7e808a"    # outer bevel slope
LIGHT = "#eceef2"    # bright bevel edge
MID = "#989aa8"      # mid bevel
INNER = "#44466c"    # inner bevel
SHADOW = "#181a48"   # inner bevel shadow

INK = "#f0f0f4"
LABEL = "#38c8e8"
LABEL_HI = "#7cf4ff"
MUTED = "#72748c"
YELLOW = "#f0e442"
RED = "#e83838"
GREEN = "#5ce46c"

TRACK = "#141638"
TRACK_DARK = "#1c1e38"

HP1 = "#2444dc"
HP2 = "#6088f4"
HP3 = "#c4ccff"
MP1 = "#20cc7c"
MP2 = "#5cecb0"
MP3 = "#b8fcf4"

# Dimmed palette for inactive window frames / disabled controls
I_TL = "#14163c"
I_TR = "#0e1030"
I_BL = "#090b24"
I_BR = "#040512"
I_BEVEL_TOP = ["#0c0d12", "#4a4c58", "#54566a", "#3a3c50", "#26283c"]
I_BEVEL_BOTTOM = ["#0c0d12", "#34364a", "#3a3c50", "#26283c", "#181a2c"]

# Bevel stack used by windows / panels / popups (5 px)
BEVEL_WIN_TOP = [OUTER, LIGHT, LIGHT, MID, INNER]
BEVEL_WIN_BOTTOM = [OUTER, SLOPE, MID, INNER, SHADOW]
BEVEL_WIN = {
    "top": BEVEL_WIN_TOP,
    "left": BEVEL_WIN_TOP,
    "bottom": BEVEL_WIN_BOTTOM,
    "right": BEVEL_WIN_BOTTOM,
}

# 4 px variant for panels
BEVEL_PANEL_TOP = [OUTER, LIGHT, MID, INNER]
BEVEL_PANEL_BOTTOM = [OUTER, SLOPE, INNER, SHADOW]
BEVEL_PANEL = {
    "top": BEVEL_PANEL_TOP,
    "left": BEVEL_PANEL_TOP,
    "bottom": BEVEL_PANEL_BOTTOM,
    "right": BEVEL_PANEL_BOTTOM,
}

# 3 px chunky button bevel
BEVEL_BTN_TOP = [OUTER, LIGHT, INNER]
BEVEL_BTN_BOTTOM = [OUTER, SLOPE, SHADOW]
BEVEL_BTN = {
    "top": BEVEL_BTN_TOP,
    "left": BEVEL_BTN_TOP,
    "bottom": BEVEL_BTN_BOTTOM,
    "right": BEVEL_BTN_BOTTOM,
}

# Inverted (sunken) 3 px bevel for text fields / pressed states
BEVEL_IN_TOP = [OUTER, INNER, SHADOW]
BEVEL_IN_BOTTOM = [OUTER, MID, LIGHT]
BEVEL_IN = {
    "top": BEVEL_IN_TOP,
    "left": BEVEL_IN_TOP,
    "bottom": BEVEL_IN_BOTTOM,
    "right": BEVEL_IN_BOTTOM,
}

# Thin 2 px bevel for list rows, tabs...
BEVEL_THIN_TOP = [OUTER, LIGHT]
BEVEL_THIN_BOTTOM = [OUTER, SLOPE]
BEVEL_THIN = {
    "top": BEVEL_THIN_TOP,
    "left": BEVEL_THIN_TOP,
    "bottom": BEVEL_THIN_BOTTOM,
    "right": BEVEL_THIN_BOTTOM,
}

BEVEL_INACTIVE = {
    "top": I_BEVEL_TOP,
    "left": I_BEVEL_TOP,
    "bottom": I_BEVEL_BOTTOM,
    "right": I_BEVEL_BOTTOM,
}

FOUR_CORNER_STOPS = {
    "topleft": (WIN_TL, WIN_TL),
    "topright": (WIN_TR, WIN_TR),
    "bottomleft": (WIN_BL, WIN_BL),
    "bottomright": (WIN_BR, WIN_BR),
    "top": (WIN_TL, WIN_TR),
    "bottom": (WIN_BL, WIN_BR),
    "left": (WIN_TL, WIN_BL),
    "right": (WIN_TR, WIN_BR),
    "center": (WIN_TL, WIN_BR),
}

DIM_CORNER_STOPS = {
    "topleft": (I_TL, I_TL),
    "topright": (I_TR, I_TR),
    "bottomleft": (I_BL, I_BL),
    "bottomright": (I_BR, I_BR),
    "top": (I_TL, I_TR),
    "bottom": (I_BL, I_BR),
    "left": (I_TL, I_BL),
    "right": (I_TR, I_BR),
    "center": (I_TL, I_BR),
}


# --------------------------------------------------------------------------
# SVG document
# --------------------------------------------------------------------------
class SVG:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.defs = []
        self.body = []
        self._n = 0

    def nid(self, stem="d"):
        self._n += 1
        return f"{stem}{self._n}"

    def add(self, s):
        self.body.append(s)

    def add_def(self, s):
        self.defs.append(s)

    def lin(self, stops, x1=0, y1=0, x2=1, y2=1, gid=None):
        """Linear gradient in objectBoundingBox units by default."""
        gid = gid or self.nid("lin")
        s = (f'<linearGradient id="{gid}" gradientUnits="objectBoundingBox" '
             f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">')
        s += stops_xml(stops)
        s += "</linearGradient>"
        self.add_def(s)
        return f"url(#{gid})"

    def radial(self, stops, cx=0.5, cy=0.5, r=0.5, fx=None, fy=None, gid=None):
        gid = gid or self.nid("rad")
        fx = cx if fx is None else fx
        fy = cy if fy is None else fy
        s = (f'<radialGradient id="{gid}" gradientUnits="objectBoundingBox" '
             f'cx="{cx}" cy="{cy}" r="{r}" fx="{fx}" fy="{fy}">')
        s += stops_xml(stops)
        s += "</radialGradient>"
        self.add_def(s)
        return f"url(#{gid})"

    def render(self):
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'<defs>{"".join(self.defs)}</defs>\n'
            + "\n".join(self.body) + "\n</svg>\n"
        )


def stops_xml(stops):
    out = ""
    for st in stops:
        off, col = st[0], st[1]
        op = st[2] if len(st) > 2 else None
        out += f'<stop offset="{off}" stop-color="{col}"'
        if op is not None:
            out += f' stop-opacity="{op}"'
        out += "/>"
    return out


# --------------------------------------------------------------------------
# Shapes
# --------------------------------------------------------------------------
def rect(x, y, w, h, fill, opacity=None, stroke=None, sw=None, rx=None):
    a = f'x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"'
    if opacity is not None:
        a += f' fill-opacity="{opacity}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw or 1}"'
    if rx:
        a += f' rx="{rx}"'
    return f"<rect {a}/>"


def path(d, fill="none", stroke=None, sw=None, opacity=None, extra=""):
    a = f'd="{d}" fill="{fill}"'
    if opacity is not None:
        a += f' fill-opacity="{opacity}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw or 1}"'
    if extra:
        a += " " + extra
    return f"<path {a}/>"


def circle(cx, cy, r, fill, opacity=None, stroke=None, sw=None):
    a = f'cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"'
    if opacity is not None:
        a += f' fill-opacity="{opacity}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw or 1}"'
    return f"<circle {a}/>"


def g(gid=None, content="", transform=None, clip=None, opacity=None):
    a = ""
    if gid:
        a += f' id="{gid}"'
    if transform:
        a += f' transform="{transform}"'
    if clip:
        a += f' clip-path="url(#{clip})"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    return f"<g{a}>{content}</g>"


def pixels(grid, x, y, scale, palette, extra=""):
    """Emit pixel-art rects from an ascii grid.

    palette maps characters to (fill, opacity or None).
    '.' and ' ' are transparent.
    """
    out = []
    for row_i, row in enumerate(grid):
        col = 0
        n = len(row)
        while col < n:
            ch = row[col]
            if ch in (".", " "):
                col += 1
                continue
            start = col
            while col < n and row[col] == ch:
                col += 1
            fill, op = palette[ch]
            out.append(rect(x + start * scale, y + row_i * scale,
                            (col - start) * scale, scale, fill, opacity=op))
    return "".join(out)


# --------------------------------------------------------------------------
# 9-slice frame
# --------------------------------------------------------------------------
PIECES = ("topleft", "top", "topright", "left", "center", "right",
          "bottomleft", "bottom", "bottomright")


def chamfer_path(piece, w, h, c):
    if table_has(piece) and c <= 0:
        return None
    if piece == "topleft":
        return f"M {c},0 H {w} V {h} H 0 V {c} Z"
    if piece == "topright":
        return f"M 0,0 H {w - c} L {w},{c} V {h} H 0 Z"
    if piece == "bottomleft":
        return f"M 0,0 H {w} V {h} H {c} L 0,{h - c} Z"
    if piece == "bottomright":
        return f"M 0,0 H {w} V {h - c} L {w - c},{h} H 0 Z"
    return None


def table_has(piece):
    return piece in ("topleft", "topright", "bottomleft", "bottomright")


def piece_markup(svg, piece, pw, ph, fill, bevel=None, chamfer=0,
                 inner_shadow=None, extra=""):
    """Render one 9-slice piece in local coordinates (0,0)-(pw,ph)."""
    content = rect(0, 0, pw, ph, fill)
    if bevel:
        if piece in ("top", "topleft", "topright"):
            for i, col in enumerate(bevel.get("top", [])):
                if i < ph:
                    content += rect(0, i, pw, 1, col)
        if piece in ("bottom", "bottomleft", "bottomright"):
            for i, col in enumerate(bevel.get("bottom", [])):
                if i < ph:
                    content += rect(0, ph - 1 - i, pw, 1, col)
        if piece in ("left", "topleft", "bottomleft"):
            for i, col in enumerate(bevel.get("left", [])):
                if i < pw:
                    content += rect(i, 0, 1, ph, col)
        if piece in ("right", "topright", "bottomright"):
            for i, col in enumerate(bevel.get("right", [])):
                if i < pw:
                    content += rect(pw - 1 - i, 0, 1, ph, col)
    if inner_shadow:
        # 1px soft dark line just inside the bevel, on the chosen sides
        sides, inset, col, op = inner_shadow
        i = inset
        if piece in ("top", "topleft", "topright") and "top" in sides and i < ph:
            content += rect(0, i, pw, 1, col, opacity=op)
        if piece in ("bottom", "bottomleft", "bottomright") and "bottom" in sides and i < ph:
            content += rect(0, ph - 1 - i, pw, 1, col, opacity=op)
        if piece in ("left", "topleft", "bottomleft") and "left" in sides and i < pw:
            content += rect(i, 0, 1, ph, col, opacity=op)
        if piece in ("right", "topright", "bottomright") and "right" in sides and i < pw:
            content += rect(pw - 1 - i, 0, 1, ph, col, opacity=op)
    content += extra
    if chamfer > 0 and piece in ("topleft", "topright", "bottomleft", "bottomright"):
        cid = svg.nid("clip")
        svg.add_def(f'<clipPath id="{cid}"><path d="{chamfer_path(piece, pw, ph, chamfer)}"/></clipPath>')
        content = f'<g clip-path="url(#{cid})">{content}</g>'
    return content


def frame(svg, prefix, x, y, w, h, m, fill, bevel=None, chamfer=0,
          hint_margins=True, extra_hints=None, inner_shadow=None,
          piece_extras=None):
    """Emit a 9-slice frame.

    prefix: "" or frame name (e.g. "normal", "north-active-tab")
    m: (top, right, bottom, left) slice margins
    fill: str, or callable(piece) -> fill paint
    bevel: dict(top=[...], left=[...], bottom=[...], right=[...]) from outside in
    piece_extras: optional callable(piece, pw, ph) -> extra svg markup (drawn
                  on top of bevel, clipped by the corner chamfer when applicable)
    """
    mt, mr, mb, ml = m
    pfx = (prefix + "-") if prefix else ""
    cw = w - ml - mr
    ch = h - mt - mb

    geo = {
        "topleft": (x, y, ml, mt),
        "top": (x + ml, y, cw, mt),
        "topright": (x + w - mr, y, mr, mt),
        "left": (x, y + mt, ml, ch),
        "center": (x + ml, y + mt, cw, ch),
        "right": (x + w - mr, y + mt, mr, ch),
        "bottomleft": (x, y + h - mb, ml, mb),
        "bottom": (x + ml, y + h - mb, cw, mb),
        "bottomright": (x + w - mr, y + h - mb, mr, mb),
    }
    for piece in PIECES:
        px, py, pw, ph = geo[piece]
        if pw <= 0 or ph <= 0:
            continue
        f = fill(piece) if callable(fill) else fill
        extra = ""
        if piece_extras:
            extra = piece_extras(piece, pw, ph) or ""
        body = piece_markup(svg, piece, pw, ph, f, bevel=bevel, chamfer=chamfer,
                            inner_shadow=inner_shadow, extra=extra)
        svg.add(g(pfx + piece, body, transform=f"translate({px},{py})"))

    if hint_margins:
        hint_fill = "#ff00ff"
        # Always emit all four hints (a zero-sized rect means "no margin on
        # this side" but still lets FrameSvg find the element).
        svg.add(rect(x + ml, y, 1, mt, hint_fill, opacity=0))
        svg.body[-1] = _with_id(svg.body[-1], pfx + "hint-top-margin")
        svg.add(rect(x + ml, y + h - mb, 1, mb, hint_fill, opacity=0))
        svg.body[-1] = _with_id(svg.body[-1], pfx + "hint-bottom-margin")
        svg.add(rect(x, y + mt, ml, 1, hint_fill, opacity=0))
        svg.body[-1] = _with_id(svg.body[-1], pfx + "hint-left-margin")
        svg.add(rect(x + w - mr, y + mt, mr, 1, hint_fill, opacity=0))
        svg.body[-1] = _with_id(svg.body[-1], pfx + "hint-right-margin")

    if extra_hints:
        for (name, hx, hy, hw, hh) in extra_hints:
            svg.add(_with_id(rect(hx, hy, hw, hh, "#ff00ff", opacity=0), pfx + name))


def _with_id(elem, eid):
    # insert id attribute right after the tag name
    return elem.replace("<rect ", f'<rect id="{eid}" ', 1)


# --------------------------------------------------------------------------
# Paint helpers
# --------------------------------------------------------------------------
def four_corner(svg, corner_colors=None, base=None):
    """Return a callable(piece) -> paint for an FF7 4-corner gradient frame.

    corner_colors optionally overrides the standard tokens; values are
    (from_color, to_color) pairs.
    """
    cc = dict(FOUR_CORNER_STOPS)
    if corner_colors:
        cc.update(corner_colors)

    cache = {}

    def fill(piece):
        if piece in cache:
            return cache[piece]
        a, b = cc[piece]
        if piece in ("topleft", "topright", "bottomleft", "bottomright"):
            paint = a
        elif piece == "top":
            paint = svg.lin([(0, a), (1, b)], 0, 0, 1, 0)
        elif piece == "bottom":
            paint = svg.lin([(0, a), (1, b)], 0, 0, 1, 0)
        elif piece == "left":
            paint = svg.lin([(0, a), (1, b)], 0, 0, 0, 1)
        elif piece == "right":
            paint = svg.lin([(0, a), (1, b)], 0, 0, 0, 1)
        else:  # center
            paint = svg.lin([(0, a), (0.55, "#000080" if a == WIN_TL else a), (1, b)], 0, 0, 1, 1)
            if base:
                paint = base
        cache[piece] = paint
        return paint

    return fill


def flat(color):
    return lambda piece: color


def lin_fill(svg, stops, x1=0, y1=0, x2=1, y2=1):
    paint = svg.lin(stops, x1, y1, x2, y2)
    return lambda piece: paint


def hp_bar_fill(svg, horizontal=True):
    """Cylindrical HP-blue gauge gradient (used for progress / highlight)."""
    if horizontal:
        paint = svg.lin([(0, HP1), (0.55, HP2), (1, HP3)], 0, 0, 1, 0)
    else:
        paint = svg.lin([(0, HP3), (0.45, HP2), (1, HP1)], 0, 0, 0, 1)
    return lambda piece: paint


def mp_bar_fill(svg, horizontal=True):
    if horizontal:
        paint = svg.lin([(0, MP1), (0.55, MP2), (1, MP3)], 0, 0, 1, 0)
    else:
        paint = svg.lin([(0, MP3), (0.45, MP2), (1, MP1)], 0, 0, 0, 1)
    return lambda piece: paint


def bevel(colors, sides=("top", "left", "bottom", "right")):
    """Build a bevel dict from one stack or a dict of stacks."""
    if isinstance(colors, dict):
        return colors
    return {
        "top": list(colors),
        "left": list(colors),
        "bottom": list(colors),
        "right": list(colors),
    }
