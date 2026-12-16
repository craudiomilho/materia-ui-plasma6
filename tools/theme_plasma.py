"""Generate the Materia-UI Plasma desktop theme (widgets + frames)."""

import math
import os

from svgkit import (
    SVG, rect, path, circle, g, pixels, frame, four_corner, flat, lin_fill,
    hp_bar_fill, mp_bar_fill, bevel,
    GROUND, WIN_TL, WIN_TR, WIN_BL, WIN_BR, OUTER, SLOPE, LIGHT, MID, INNER,
    SHADOW, INK, LABEL, LABEL_HI, MUTED, YELLOW, RED, GREEN,
    TRACK, TRACK_DARK, HP1, HP2, HP3, MP1, MP2, MP3,
    BEVEL_WIN, BEVEL_PANEL, BEVEL_BTN, BEVEL_IN, BEVEL_THIN, BEVEL_INACTIVE,
    FOUR_CORNER_STOPS, DIM_CORNER_STOPS,
)

# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
class Stack:
    """Collect frames and lay them out in rows so every SVG renders nicely."""

    def __init__(self, w, h, gap=3):
        self.w = w
        self.h = h
        self.gap = gap
        self.calls = []

    def add(self, prefix, m, fill_fn, **kw):
        self.calls.append((prefix, m, fill_fn, kw))

    def finish(self, real_path):
        svg = SVG(self.w, len(self.calls) * (self.h + self.gap) - self.gap)
        for i, (prefix, m, fill_fn, kw) in enumerate(self.calls):
            fill = fill_fn(svg) if callable(fill_fn) else fill_fn
            frame(svg, prefix, 0, i * (self.h + self.gap), self.w, self.h,
                  m, fill, **kw)
        write(svg, real_path)


def make_special_corners(tl, tr, bl, br):
    """Build a four_corner corner dict from 4 flat colours."""
    return {
        "topleft": (tl, tl), "topright": (tr, tr),
        "bottomleft": (bl, bl), "bottomright": (br, br),
        "top": (tl, tr), "bottom": (bl, br),
        "left": (tl, bl), "right": (tr, br),
        "center": (tl, br),
    }


def corner_spec(spec):
    """Wrap a corner dict into a fill_fn(svg) for Stack."""
    return lambda svg: four_corner(svg, spec)


def simple_spec(svg, c1, c2, horizontal=False):
    if horizontal:
        return lambda piece: svg.lin([(0, c1), (1, c2)], 0, 0, 1, 0)
    return lambda piece: svg.lin([(0, c1), (1, c2)], 0, 0, 0, 1)


def lin_fn(stops, x1=0, y1=0, x2=1, y2=1):
    return lambda svg: lin_fill(svg, stops, x1, y1, x2, y2)


def alpha_fn(c1, c2, op, x1=0, y1=0, x2=0, y2=1):
    return lambda svg: (lambda piece: svg.lin([(0, c1, op), (1, c2, op)], x1, y1, x2, y2))


PIX = {
    "o": (OUTER, None), "h": (LIGHT, None), "s": (SLOPE, None),
    "m": (MID, None), "i": (INNER, None), "d": (SHADOW, None),
    "D": ("#050826", None), "k": ("#000000", None), "w": (INK, None),
    "c": (LABEL, None), "C": (LABEL_HI, None), "y": (YELLOW, None),
    "r": (RED, None), "g": (GREEN, None), "b": (HP1, None),
    "B": (HP2, None), "L": (HP3, None), "t": ("#000000", 0.55),
    "T": ("#000000", 0.35), "x": ("#ffffff", None),
}


def circle_map(n, layers, cx=None, cy=None):
    cx = (n - 1) / 2.0 if cx is None else cx
    cy = (n - 1) / 2.0 if cy is None else cy
    rows = []
    for y in range(n):
        row = ""
        for x in range(n):
            d = math.hypot(x - cx, y - cy)
            ch = "."
            # layers are listed outermost -> innermost, so walk backwards
            for rmax, c in reversed(layers):
                if d <= rmax:
                    ch = c
                    break
            row += ch
        rows.append(row)
    return rows


def rot_cw(grid):
    h, w = len(grid), len(grid[0])
    return ["".join(grid[h - 1 - x][y] for x in range(h)) for y in range(w)]


def rot_ccw(grid):
    h, w = len(grid), len(grid[0])
    return ["".join(grid[x][w - 1 - y] for x in range(h)) for y in range(w)]


def flip_v(grid):
    return list(reversed(grid))


# --------------------------------------------------------------------------
# backgrounds
# --------------------------------------------------------------------------
def make_background(path_, margin=7, chamfer=3, size=80):
    st = Stack(size, size, gap=0)
    st.add("", (margin,) * 4, lambda s: four_corner(s), bevel=BEVEL_WIN,
           chamfer=chamfer)
    st.finish(path_)


def make_panel_background(path_):
    W, H = 88, 64
    st = Stack(W, H, gap=3)
    st.add("", (5, 5, 5, 5), lambda s: four_corner(s), bevel=BEVEL_PANEL,
           chamfer=3, piece_extras=_panel_gloss)
    st.add("thick", (6, 6, 6, 6), lambda s: four_corner(s), bevel=BEVEL_WIN,
           chamfer=3)
    st.add("floating", (5, 5, 5, 5), lambda s: four_corner(s), bevel=BEVEL_PANEL,
           chamfer=4, piece_extras=_panel_gloss)
    st.finish(path_)


def _panel_gloss(piece, pw, ph):
    if piece == "center":
        return rect(0, 0, pw, 1, INK, opacity=0.10)
    return ""


def make_tooltip(path_, size=64):
    st = Stack(size, size, gap=0)
    st.add("", (5,) * 4, lambda s: four_corner(s), bevel=BEVEL_WIN, chamfer=2)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/button.svg
# --------------------------------------------------------------------------
HOVER_SPEC = make_special_corners("#1a4ce0", "#1438c0", "#0a2488", "#06124c")
PRESSED_SPEC = make_special_corners("#000060", "#000048", "#000030", "#000018")
FOCUS_SPEC = make_special_corners("#1640c8", "#1030a8", "#0a2080", "#061248")
TASKS_FOCUS_SPEC = make_special_corners("#0e30d8", "#0a20a8", "#081a80", "#040a44")
TILESEL_SPEC = make_special_corners("#2a58f0", "#1c3cd0", "#102490", "#08124e")
TAB_SPEC = make_special_corners("#1438d0", "#0e28a8", "#0a1c80", "#061248")


def make_button(path_):
    W, H = 48, 36
    M = (4, 4, 4, 4)
    focus_bevel = {
        "top": [OUTER, LABEL_HI, LIGHT, INNER],
        "left": [OUTER, LABEL_HI, LIGHT, INNER],
        "bottom": [OUTER, LABEL, SLOPE, SHADOW],
        "right": [OUTER, LABEL, SLOPE, SHADOW],
    }
    st = Stack(W, H)
    for p in ("normal", "toolbutton-normal"):
        st.add(p, M, lambda s: four_corner(s), bevel=BEVEL_BTN, chamfer=2)
    for p in ("hover", "toolbutton-hover"):
        st.add(p, M, corner_spec(HOVER_SPEC), bevel=BEVEL_BTN, chamfer=2)
    for p in ("pressed", "toolbutton-pressed"):
        st.add(p, M, corner_spec(PRESSED_SPEC), bevel=BEVEL_IN, chamfer=2)
    for p in ("focus", "toolbutton-focus"):
        st.add(p, M, corner_spec(FOCUS_SPEC), bevel=focus_bevel, chamfer=2)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/lineedit.svg
# --------------------------------------------------------------------------
def make_lineedit(path_):
    W, H = 48, 36
    M = (4, 4, 4, 4)
    focus_bevel = {
        "top": [OUTER, LABEL, LABEL_HI],
        "left": [OUTER, LABEL, LABEL_HI],
        "bottom": [OUTER, LABEL_HI, LABEL],
        "right": [OUTER, LABEL_HI, LABEL],
    }
    hover_bevel = {
        "top": [OUTER, INNER, SHADOW],
        "left": [OUTER, INNER, SHADOW],
        "bottom": [OUTER, LIGHT, LIGHT],
        "right": [OUTER, LIGHT, LIGHT],
    }
    st = Stack(W, H)
    st.add("base", M, lambda s: (lambda p: s.lin([(0, "#0c1444"), (0.5, "#080e32"), (1, "#040720")], 0, 0, 0, 1)),
           bevel=BEVEL_IN, chamfer=2)
    st.add("hover", M, lambda s: (lambda p: s.lin([(0, "#101c58"), (0.5, "#0a1240"), (1, "#050a2a")], 0, 0, 0, 1)),
           bevel=hover_bevel, chamfer=2)
    st.add("focus", M, lambda s: (lambda p: s.lin([(0, "#0a123e"), (1, "#040720")], 0, 0, 0, 1)),
           bevel=focus_bevel, chamfer=2)
    st.add("focusframe", M, lambda s: (lambda p: s.lin([(0, "#0a123e"), (1, "#040720")], 0, 0, 0, 1)),
           bevel=focus_bevel, chamfer=2)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/frame.svg
# --------------------------------------------------------------------------
def make_frame(path_):
    W, H = 40, 40
    raised_bevel = {
        "top": [OUTER, LIGHT, MID], "left": [OUTER, LIGHT, MID],
        "bottom": [OUTER, SLOPE, SHADOW], "right": [OUTER, SLOPE, SHADOW],
    }
    st = Stack(W, H)
    st.add("plain", (3,) * 4, "none",
           bevel={"top": [INNER], "left": [INNER], "bottom": [INNER], "right": [INNER]})
    st.add("border", (2,) * 4, "none",
           bevel={"top": [MID], "left": [MID], "bottom": [MID], "right": [MID]})
    st.add("raised", (4,) * 4, lambda s: four_corner(s), bevel=raised_bevel,
           chamfer=2)
    st.add("sunken", (4,) * 4, lin_fn([(0, "#050826"), (1, "#0a123e")]),
           bevel=BEVEL_IN, chamfer=2)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/listitem.svg
# --------------------------------------------------------------------------
def _sel_bar(piece, pw, ph):
    if piece in ("left", "topleft", "bottomleft") and pw >= 4:
        return rect(0, 0, 3, ph, LABEL_HI) + rect(3, 0, 1, ph, "#0e1a5c")
    return ""


def make_listitem(path_):
    W, H = 64, 34
    hover_bevel = {"top": [LABEL_HI], "left": [LABEL_HI],
                   "bottom": [SHADOW], "right": [SHADOW]}
    pressed_bevel = {"top": [SHADOW], "left": [SHADOW],
                     "bottom": [LABEL], "right": [SHADOW]}
    section_bevel = {"top": [], "left": [], "bottom": [MID, SHADOW], "right": []}
    st = Stack(W, H)
    st.add("normal", (2,) * 4, "none")
    st.add("hover", (3, 3, 3, 7),
           lin_fn([(0, "#2c58ec"), (0.55, "#1c3ac0"), (1, "#132580")], 0, 0, 1, 0),
           bevel=hover_bevel, piece_extras=_sel_bar)
    st.add("pressed", (3, 3, 3, 7),
           lin_fn([(0, "#132680"), (1, "#0a1346")], 0, 0, 1, 0),
           bevel=pressed_bevel, piece_extras=_sel_bar)
    st.add("section", (3, 3, 4, 3), lin_fn([(0, "#050b30"), (1, "#02041a")]),
           bevel=section_bevel)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/viewitem.svg
# --------------------------------------------------------------------------
def make_viewitem(path_):
    W, H = 64, 64
    sel_bevel = {"top": [OUTER, LIGHT], "left": [OUTER, LIGHT],
                 "bottom": [OUTER, SLOPE], "right": [OUTER, SLOPE]}
    sel_hover_bevel = {"top": [OUTER, LABEL_HI], "left": [OUTER, LABEL_HI],
                       "bottom": [OUTER, LABEL], "right": [OUTER, LABEL]}
    st = Stack(W, H)
    st.add("normal", (2,) * 4, "none")
    st.add("hover", (3,) * 4, lin_fn([(0, "#2348d6"), (1, "#13227a")], 0, 0, 1, 1),
           bevel={"top": [LABEL], "left": [LABEL], "bottom": [SHADOW], "right": [SHADOW]},
           chamfer=2)
    st.add("selected", (4,) * 4, corner_spec(TILESEL_SPEC), bevel=sel_bevel,
           chamfer=2)
    st.add("selected+hover", (4,) * 4, corner_spec(TILESEL_SPEC),
           bevel=sel_hover_bevel, chamfer=2)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/menubaritem.svg
# --------------------------------------------------------------------------
def make_menubaritem(path_):
    W, H = 44, 28
    st = Stack(W, H)
    st.add("normal", (2,) * 4, "none")
    st.add("hover", (3,) * 4, lin_fn([(0, "#2c58ec"), (0.55, "#1c3ac0"), (1, "#132580")], 0, 0, 1, 0),
           bevel={"top": [LABEL_HI], "left": [LABEL], "bottom": [SHADOW], "right": [SHADOW]})
    st.add("pressed", (3,) * 4, lin_fn([(0, "#132680"), (1, "#0a1346")], 0, 0, 1, 0),
           bevel={"top": [SHADOW], "left": [SHADOW], "bottom": [LABEL], "right": [SHADOW]})
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/tabbar.svg
# --------------------------------------------------------------------------
def make_tabbar(path_):
    W, H = 64, 38
    top_bev = {
        "top": [OUTER, LIGHT, INNER], "left": [OUTER, LIGHT, INNER],
        "bottom": [OUTER, INNER, SHADOW], "right": [OUTER, SLOPE, INNER],
    }
    st = Stack(W, H)
    b = dict(top_bev); b["bottom"] = []
    st.add("north-active-tab", (4, 4, 0, 4), corner_spec(TAB_SPEC), bevel=b, chamfer=2)
    b = dict(top_bev); b["top"] = []
    st.add("south-active-tab", (0, 4, 4, 4), corner_spec(TAB_SPEC), bevel=b, chamfer=2)
    b = dict(top_bev); b["right"] = []
    st.add("west-active-tab", (4, 0, 4, 4), corner_spec(TAB_SPEC), bevel=b, chamfer=2)
    b = dict(top_bev); b["left"] = []
    st.add("east-active-tab", (4, 4, 4, 0), corner_spec(TAB_SPEC), bevel=b, chamfer=2)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/tasks.svg
# --------------------------------------------------------------------------
def make_tasks(path_):
    W, H = 72, 44
    n_bevel = {"top": [OUTER, INNER, SLOPE], "left": [OUTER, INNER, SLOPE],
               "bottom": [OUTER, SHADOW, INNER], "right": [OUTER, SHADOW, INNER]}
    f_bevel = {"top": [OUTER, LABEL_HI, LIGHT, INNER],
               "left": [OUTER, LABEL_HI, LIGHT, INNER],
               "bottom": [OUTER, LABEL, SLOPE, SHADOW],
               "right": [OUTER, LABEL, SLOPE, SHADOW]}
    m_bevel = {"top": [OUTER, INNER], "left": [OUTER, INNER],
               "bottom": [OUTER, SHADOW], "right": [OUTER, SHADOW]}
    a_bevel = {"top": [OUTER, YELLOW, YELLOW], "left": [OUTER, YELLOW, YELLOW],
               "bottom": [OUTER, RED, RED], "right": [OUTER, RED, RED]}
    p_bevel = {"top": [LABEL_HI], "left": [LABEL_HI],
               "bottom": [LABEL_HI], "right": [LABEL_HI]}

    states = [
        ("normal", (4,) * 4, alpha_fn("#00002a", "#000014", 0.58, 0, 0, 1, 1), n_bevel, 2),
        ("hover", (5,) * 4, corner_spec(HOVER_SPEC), BEVEL_BTN, 2),
        ("focus", (5,) * 4, corner_spec(TASKS_FOCUS_SPEC), f_bevel, 2),
        ("minimized", (4,) * 4, alpha_fn("#030618", "#01020a", 0.7), m_bevel, 2),
        ("attention", (5,) * 4, lin_fn([(0, "#521420"), (0.5, "#300a12"), (1, "#180408")]), a_bevel, 2),
        ("progress", (3,) * 4, alpha_fn(LABEL, HP2, 0.34), p_bevel, 2),
    ]
    st = Stack(W, H)
    for pref in ("", "north-", "south-", "east-", "west-"):
        for name, m, fill, bev, ch in states:
            st.add(pref + name, m, fill, bevel=bev, chamfer=ch)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/scrollbar.svg
# --------------------------------------------------------------------------
def make_scrollbar(path_):
    W, H = 24, 24
    st = Stack(W, H)
    bg_bevel = {"top": [OUTER], "left": [OUTER], "bottom": [OUTER], "right": [OUTER]}
    st.add("background-vertical", (3,) * 4, lin_fn([(0, "#0b1248"), (1, "#04061e")]), bevel=bg_bevel)
    st.add("background-horizontal", (3,) * 4, lin_fn([(0, "#0b1248"), (1, "#04061e")]), bevel=bg_bevel)
    st.add("slider", (4,) * 4, lin_fn([(0, LABEL_HI), (0.35, HP2), (1, HP1)]),
           bevel={"top": [OUTER, LIGHT], "left": [OUTER, LIGHT],
                  "bottom": [OUTER, SLOPE], "right": [OUTER, SLOPE]}, chamfer=2)
    st.add("mouseover-slider", (4,) * 4, lin_fn([(0, "#d8fbff"), (0.4, LABEL_HI), (1, LABEL)]),
           bevel={"top": [OUTER, LABEL_HI], "left": [OUTER, LABEL_HI],
                  "bottom": [OUTER, LABEL], "right": [OUTER, LABEL]}, chamfer=2)
    st.add("sunken-slider", (4,) * 4, lin_fn([(0, "#16309c"), (1, "#0a1650")]),
           bevel=BEVEL_IN, chamfer=2)
    st.add("", (2,) * 4, "none",
           extra_hints=[("hint-scrollbar-size", 0, 0, 10, 10)])
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/scrollwidget.svg
# --------------------------------------------------------------------------
def make_scrollwidget(path_):
    st = Stack(24, 24, gap=0)
    st.add("border", (2,) * 4, "none",
           bevel={"top": [INNER], "left": [INNER], "bottom": [INNER], "right": [INNER]})
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/slider.svg
# --------------------------------------------------------------------------
KNOB = [
    "..oooooooo..",
    ".ohhhhhhhho.",
    "ohccccccccso",
    "ohcBBBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBbBBBBcso",
    "ohcBBBBBBcso",
    "omssssssssdo",
    ".odddddddo..",
]

KNOB_HOVER = [
    "..oooooooo..",
    ".oCCCCCCCCo.",
    "oCCCCCCCCCCo",
    "oCCcBBBBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBbbBcCCo",
    "oCCcBBBBcCCo",
    "oCCssssssCCo",
    ".oCCCCCCCCo.",
    "..oooooooo..",
]

KNOB_FOCUS = [
    (r.replace("h", "y").replace("c", "C").replace("s", "y")
      .replace("m", "y").replace("d", "y"))
    for r in KNOB
]

KNOB_SHADOW = [
    "".join("t" if ch != "." else "." for ch in r)
    for r in KNOB
]


def make_slider(path_):
    svg = SVG(150, 76)
    groove_bevel = {"top": [OUTER, INNER], "left": [OUTER, INNER],
                    "bottom": [OUTER, MID], "right": [OUTER, MID]}
    frame(svg, "groove", 2, 2, 48, 24, (4,) * 4,
          lin_fn([(0, "#02041a"), (1, "#0b1140")])(svg), bevel=groove_bevel,
          chamfer=1)
    frame(svg, "groove-highlight", 54, 2, 48, 24, (4,) * 4,
          hp_bar_fill(svg, True),
          bevel={"top": [OUTER, LIGHT], "left": [OUTER, LIGHT],
                 "bottom": [OUTER, SLOPE], "right": [OUTER, SLOPE]}, chamfer=1)
    # horizontal handles row
    y = 32
    svg.add(g("horizontal-slider-handle", pixels(KNOB, 4, y, 1, PIX)))
    svg.add(g("horizontal-slider-hover", pixels(KNOB_HOVER, 22, y, 1, PIX)))
    svg.add(g("horizontal-slider-focus", pixels(KNOB_FOCUS, 40, y, 1, PIX)))
    svg.add(g("horizontal-slider-shadow", pixels(KNOB_SHADOW, 58, y + 2, 1, PIX)))
    # vertical handles row
    vy = 56
    svg.add(g("vertical-slider-handle", pixels(rot_cw(KNOB), 4, vy, 1, PIX)))
    svg.add(g("vertical-slider-hover", pixels(rot_cw(KNOB_HOVER), 26, vy, 1, PIX)))
    svg.add(g("vertical-slider-focus", pixels(rot_cw(KNOB_FOCUS), 48, vy, 1, PIX)))
    svg.add(g("vertical-slider-shadow", pixels(rot_cw(KNOB_SHADOW), 70, vy, 1, PIX)))
    svg.add(rect(110, 2, 12, 17, "#ff00ff", opacity=0))
    svg.body[-1] = svg.body[-1].replace("<rect ", '<rect id="hint-handle-size" ', 1)
    write(svg, path_)


# --------------------------------------------------------------------------
# widgets/checkmarks.svg + radiobutton.svg
# --------------------------------------------------------------------------
def _checkbox_grid():
    n = 16
    grid = []
    for y in range(n):
        row = []
        for x in range(n):
            if x in (0, n - 1) or y in (0, n - 1):
                c = "o"
            elif (y in (1, 2) and x <= n - 3) or (x in (1, 2) and y <= n - 3):
                c = "h"
            elif x in (n - 3, n - 2) or y in (n - 3, n - 2):
                c = "s"
            elif x == 3 or y == 3:
                c = "i"
            else:
                c = "D"
            row.append(c)
        grid.append(row)
    # crisp 1px inner outline on top-left
    for x in range(4, n - 2):
        grid[4][x] = "i"
    for y in range(4, n - 2):
        grid[y][4] = "i"
    check = [(11, 5), (10, 6), (9, 7), (8, 8), (7, 9), (6, 10),
             (5, 9), (4, 8), (5, 8), (6, 9), (7, 8), (8, 7),
             (9, 6), (10, 5), (11, 5), (5, 9), (4, 8)]
    for (x, y) in check:
        grid[y][x] = "C"
    # make the check 2px thick on the long arm
    for (x, y) in [(10, 7), (9, 8), (8, 9), (7, 10), (6, 9), (5, 8)]:
        grid[y][x] = "C"
    return ["".join(r) for r in grid]


def _radio_plain():
    g_ = circle_map(16, [(7.7, "o"), (6.6, "h"), (5.4, "i"), (4.6, "D")])
    rows = []
    for y, row in enumerate(g_):
        r = ""
        for x, ch in enumerate(row):
            if ch == "h" and (x - 7.5) + (y - 7.5) > 1.5:
                ch = "s"
            r += ch
        rows.append(r)
    return rows


def _radio_checked():
    g_ = circle_map(16, [(7.7, "o"), (6.6, "b"), (5.6, "i"), (5.0, "b"),
                         (3.9, "B"), (2.2, "L"), (1.1, "C")])
    rows = []
    for y, row in enumerate(g_):
        r = ""
        for x, ch in enumerate(row):
            s = (x - 7.5) + (y - 7.5)
            if ch == "b" and s < -2.0:
                ch = "B"
            if ch == "b" and s > 2.6:
                ch = "i"
            if ch == "B" and s < -2.8:
                ch = "L"
            r += ch
        rows.append(r)
    return rows


def _radio_ring(color):
    rows = []
    for y in range(16):
        r = ""
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            r += color if (6.45 < d <= 7.55) else "."
        rows.append(r)
    return rows


def _radio_symbol():
    grid = ["." * 16 for _ in range(16)]
    for (x, y) in [(7, 7), (8, 7), (7, 8), (8, 8)]:
        grid[y] = grid[y][:x] + "x" + grid[y][x + 1:]
    return grid


def _radio_shadow():
    rows = []
    for y in range(16):
        r = ""
        for x in range(16):
            d = math.hypot(x - 8.3, y - 8.3)
            r += "t" if d <= 7.6 else "."
        rows.append(r)
    return rows


def make_checkmarks(path_):
    svg = SVG(48, 20)
    svg.add(g("checkbox", pixels(_checkbox_grid(), 2, 2, 1, PIX)))
    svg.add(g("radiobutton", pixels(_radio_checked(), 22, 2, 1, PIX) +
              pixels(_radio_symbol(), 22, 2, 1, PIX)))
    write(svg, path_)


def make_radiobutton(path_):
    svg = SVG(84, 24)
    svg.add(g("normal", pixels(_radio_plain(), 2, 4, 1, PIX)))
    svg.add(g("checked", pixels(_radio_checked(), 20, 4, 1, PIX)))
    svg.add(g("symbol", pixels(_radio_symbol(), 20, 4, 1, PIX)))
    svg.add(g("hover", pixels(_radio_ring("C"), 38, 4, 1, PIX)))
    svg.add(g("focus", pixels(_radio_ring("y"), 56, 4, 1, PIX)))
    svg.add(g("shadow", pixels(_radio_shadow(), 2, 4, 1, PIX), opacity=0.6))
    svg.add(rect(2, 0, 16, 16, "#ff00ff", opacity=0))
    svg.body[-1] = svg.body[-1].replace("<rect ", '<rect id="hint-size" ', 1)
    write(svg, path_)


# --------------------------------------------------------------------------
# widgets/switch.svg
# --------------------------------------------------------------------------
def make_switch(path_):
    W, H = 64, 36
    svg = SVG(110, 54)
    inactive_bevel = {"top": [OUTER, INNER], "left": [OUTER, INNER],
                      "bottom": [OUTER, MID], "right": [OUTER, MID]}
    active_bevel = {"top": [OUTER, LIGHT], "left": [OUTER, LIGHT],
                    "bottom": [OUTER, SLOPE], "right": [OUTER, SLOPE]}
    frame(svg, "inactive", 2, 2, W, 20, (4, 9, 4, 9),
          lin_fn([(0, "#060b30"), (1, "#02041a")])(svg), bevel=inactive_bevel,
          chamfer=0)
    frame(svg, "active", 2, 26, W, 20, (4, 9, 4, 9),
          lambda p: svg.lin([(0, HP1), (0.55, HP2), (1, HP3)], 0, 0, 0, 1),
          bevel=active_bevel, chamfer=0)

    knob = [
        "..oooooooo..", ".ohhhhhhhho.", "ohccccccccso", "ohcBBBBBBcso",
        "ohcBBBBBBcso", "ohcBBBBBBcso", "ohcBBBBBBcso", "ohcBBBBBBcso",
        "ohcBBBBBBcso", "ohcBBBBBBcso", "ohcBBBBBBcso", "ohcBBBBBBcso",
        "ohcBBBBBBcso", "ohcBBBBBBcso", "ohcBBBBBBcso", "omssssssssdo",
        ".odddddddo..", "..oooooooo..",
    ]
    knob_hover = [
        "..oooooooo..", ".oCCCCCCCCo.", "oCCcBBBBcCCo", "oCCcBbbBcCCo",
        "oCCcBbbBcCCo", "oCCcBbbBcCCo", "oCCcBbbBcCCo", "oCCcBbbBcCCo",
        "oCCcBbbBcCCo", "oCCcBbbBcCCo", "oCCcBbbBcCCo", "oCCcBbbBcCCo",
        "oCCcBbbBcCCo", "oCCcBbbBcCCo", "oCCcBbbBcCCo", "oCCcBBBBcCCo",
        "oCCssssssCCo", ".oCCCCCCCCo.", "..oooooooo..",
    ]
    svg.add(g("handle", pixels(knob, 4, 30, 1, PIX)))
    svg.add(g("handle-hover", pixels(knob_hover, 22, 30, 1, PIX)))
    svg.add(g("handle-focus", pixels([r.replace("C", "y") for r in knob_hover], 40, 30, 1, PIX)))
    svg.add(g("handle-pressed", pixels(knob, 58, 30, 1, PIX), opacity=0.8))
    svg.add(g("handle-shadow", pixels(["t" * 12 for _ in range(19)], 76, 31, 1, PIX)))
    svg.add(rect(2, 26, 44, 20, "#ff00ff", opacity=0))
    svg.body[-1] = svg.body[-1].replace("<rect ", '<rect id="hint-bar-size" ', 1)
    write(svg, path_)


# --------------------------------------------------------------------------
# widgets/pager.svg
# --------------------------------------------------------------------------
def make_pager(path_):
    W, H = 36, 24
    a_bevel = {"top": [OUTER, LABEL_HI], "left": [OUTER, LABEL_HI],
               "bottom": [OUTER, LABEL], "right": [OUTER, LABEL]}
    st = Stack(W, H)
    st.add("normal", (3,) * 4, lin_fn([(0, "#0a1244"), (1, "#04061c")]),
           bevel=bevel([INNER]), chamfer=1)
    st.add("hover", (3,) * 4, lin_fn([(0, "#16287a"), (1, "#0a1248")]),
           bevel=bevel([LABEL]), chamfer=1)
    st.add("active", (3,) * 4, lin_fn([(0, "#2a58f0"), (0.5, "#1c3cc8"), (1, "#0c1c70")]),
           bevel=a_bevel, chamfer=1)
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/plasmoidheading.svg
# --------------------------------------------------------------------------
def make_plasmoidheading(path_):
    W, H = 64, 36
    hdr_bevel = {"top": [OUTER, LIGHT, INNER], "left": [OUTER, MID, INNER],
                 "bottom": [OUTER, SLOPE, INNER], "right": [OUTER, SLOPE, INNER]}
    st = Stack(W, H)
    st.add("header", (4,) * 4, lin_fn([(0, "#0a1c9c"), (1, "#050f5c")]),
           bevel=hdr_bevel, chamfer=2)
    st.add("footer", (3,) * 4, lin_fn([(0, "#050b34"), (1, "#02041a")]),
           bevel=bevel([OUTER, INNER]), chamfer=2)
    st.finish(path_)


def make_toolbar(path_):
    st = Stack(24, 24)
    st.add("", (2,) * 4, "none")
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/arrows.svg
# --------------------------------------------------------------------------
ARROW_UP = [
    ".....oo.....",
    "....ohho....",
    "...ohhhho...",
    "..ohhhhhho..",
    ".ohhhhhhhho.",
    "ohhhhhhhhhho",
    "oooooooooooo",
]


def make_arrows(path_):
    up = ARROW_UP
    down = flip_v(up)
    left = rot_ccw(up)
    right = rot_cw(up)
    svg = SVG(64, 30)
    svg.add(g("up-arrow", pixels(up, 2, 4, 1, PIX)))
    svg.add(g("down-arrow", pixels(down, 18, 14, 1, PIX)))
    svg.add(g("left-arrow", pixels(left, 34, 4, 1, PIX)))
    svg.add(g("right-arrow", pixels(right, 48, 4, 1, PIX)))
    write(svg, path_)


# --------------------------------------------------------------------------
# misc tiny widgets
# --------------------------------------------------------------------------
def make_calendar(path_):
    svg = SVG(16, 16)
    star = [
        "........",
        "...oo...",
        "..oCCo..",
        ".oCCCCo.",
        ".oCCCCo.",
        "..oCCo..",
        "...oo...",
        "........",
    ]
    svg.add(g("event", pixels(star, 4, 4, 1, PIX)))
    write(svg, path_)


def make_line(path_):
    svg = SVG(20, 20)
    svg.add(g("vertical-line", rect(9, 0, 2, 20, INNER) + rect(9, 0, 1, 20, SLOPE)))
    svg.add(g("horizontal-line", rect(0, 9, 20, 2, INNER) + rect(0, 9, 20, 1, SLOPE)))
    write(svg, path_)


def make_glowbar(path_):
    st = Stack(32, 32, gap=0)
    st.add("", (8,) * 4, alpha_fn(LABEL, LABEL, 0.16, 0, 0, 1, 1), chamfer=4,
           extra_hints=[("hint-glow-radius", 0, 0, 4, 4)])
    st.finish(path_)


def make_translucentbackground(path_):
    st = Stack(80, 80, gap=0)
    st.add("", (7,) * 4, lambda s: four_corner(s), bevel=BEVEL_WIN, chamfer=3)
    st.finish(path_)


def make_dragger(path_):
    st = Stack(32, 32, gap=0)
    st.add("", (4,) * 4, alpha_fn("#00002a", "#000014", 0.5),
           bevel=bevel([OUTER, INNER]), chamfer=2,
           extra_hints=[("hint-preferred-icon-size", 0, 0, 16, 16)])
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/busywidget.svg  (FF7 materia spinner)
# --------------------------------------------------------------------------
def _spinner(size, count=8, block=4, start_angle=-90):
    cx = cy = size / 2.0
    r = size / 2.0 - block * 0.9
    out = []
    cols = [LABEL_HI, LABEL_HI, LABEL, LABEL, HP2, HP2, HP1, "#16309c"]
    for i in range(count):
        a = math.radians(start_angle + i * 360.0 / count)
        x = round(cx + r * math.cos(a) - block / 2.0)
        y = round(cy + r * math.sin(a) - block / 2.0)
        out.append(rect(x, y, block, block, cols[i % len(cols)]))
    return "".join(out)


def make_busywidget(path_):
    svg = SVG(40, 36)
    svg.add(g("busywidget", _spinner(32, 8, 5)))
    svg.add(g("22-22-busywidget", _spinner(22, 8, 3)))
    svg.add(g("16-16-busywidget", _spinner(16, 8, 2)))
    dim = (_spinner(32, 8, 5).replace(LABEL_HI, MUTED).replace(LABEL, MUTED)
           .replace(HP2, "#4a4c66").replace(HP1, "#3a3c54").replace("#16309c", "#2a2c40"))
    svg.add(g("stopped", dim))
    svg.add(rect(36, 0, 4, 4, "#ff00ff", opacity=0))
    svg.body[-1] = svg.body[-1].replace("<rect ", '<rect id="hint-rotation-angle" ', 1)
    write(svg, path_)


# --------------------------------------------------------------------------
# widgets/bar_meter_horizontal.svg / vertical
# --------------------------------------------------------------------------
def make_bar_meter(path_, horizontal=True):
    W, H = 64, 32
    in_bevel = {"top": [OUTER, INNER], "left": [OUTER, INNER],
                "bottom": [OUTER, MID], "right": [OUTER, MID]}
    act_bevel = {"top": [OUTER, LIGHT], "left": [OUTER, LIGHT],
                 "bottom": [OUTER, SLOPE], "right": [OUTER, SLOPE]}
    st = Stack(W, H)
    st.add("bar-inactive", (4,) * 4,
           lin_fn([(0, "#0e1238"), (0.5, "#0a0e2c"), (1, "#050722")]),
           bevel=in_bevel, chamfer=1)
    st.add("bar-active", (4,) * 4,
           lambda s: hp_bar_fill(s, horizontal=horizontal),
           bevel=act_bevel, chamfer=1,
           extra_hints=[("hint-bar-size", 0, 0, 16, 16)])
    st.finish(path_)


# --------------------------------------------------------------------------
# widgets/clock.svg
# --------------------------------------------------------------------------
def make_clock(path_):
    S = 128
    c = 64
    svg = SVG(S, S)
    face = ""
    face += circle(c, c, 61, OUTER)
    face += circle(c, c, 59, LIGHT)
    face += circle(c, c, 57, MID)
    face += circle(c, c, 55, INNER)
    face += circle(c, c, 53, SHADOW)
    gid = svg.nid("clockgrad")
    svg.add_def(
        f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{c}" cy="{c}" r="54">'
        f'<stop offset="0" stop-color="#1434c4"/>'
        f'<stop offset="0.55" stop-color="#081468"/>'
        f'<stop offset="1" stop-color="#02041a"/></radialGradient>'
    )
    face += circle(c, c, 52, f"url(#{gid})")
    face += f'<circle cx="{c}" cy="{c}" r="44" fill="none" stroke="{INNER}" stroke-width="1" stroke-opacity="0.7"/>'
    for i in range(12):
        a = math.radians(i * 30)
        r1, r2 = 41, 48
        x1, y1 = c + r1 * math.sin(a), c - r1 * math.cos(a)
        x2, y2 = c + r2 * math.sin(a), c - r2 * math.cos(a)
        col = LABEL_HI if i % 3 == 0 else INK
        w = 3 if i % 3 == 0 else 2
        face += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}"/>'
    svg.add(g("ClockFace", face))

    def hand(length, width, color, outline=True, tail=8):
        s = ""
        x0 = c - width / 2.0
        if outline:
            s += rect(x0 - 1, c - length - 1, width + 2, length + tail + 2, OUTER)
        s += rect(x0, c - length, width, length + tail, color)
        s += rect(x0, c - length, 1, length + tail, INK, opacity=0.55)
        return s

    svg.add(g("HourHandShadow", hand(27, 7, "#000000", outline=False),
              transform="translate(2,3)", opacity=0.5))
    svg.add(g("MinuteHandShadow", hand(39, 5, "#000000", outline=False),
              transform="translate(2,3)", opacity=0.5))
    svg.add(g("HourHand", hand(27, 7, LIGHT)))
    svg.add(g("MinuteHand", hand(39, 5, INK)))
    svg.add(g("SecondHandShadow", rect(c - 1, c - 46, 3, 56, "#000000"),
              transform="translate(2,3)", opacity=0.5))
    svg.add(g("SecondHand", rect(c - 1, c - 46, 2, 56, YELLOW) + rect(c - 4, c - 2, 8, 8, YELLOW)))
    svg.add(g("HandCenterScrew", circle(c, c, 6, OUTER) + circle(c, c, 4, LIGHT) + circle(c, c, 2, LABEL)))
    glass = ('<path d="M 26 44 A 46 46 0 0 1 78 20" fill="none" stroke="#ffffff" '
             'stroke-opacity="0.18" stroke-width="5" stroke-linecap="round"/>'
             '<path d="M 22 62 A 44 44 0 0 1 30 46" fill="none" stroke="#ffffff" '
             'stroke-opacity="0.14" stroke-width="3" stroke-linecap="round"/>')
    svg.add(g("Glass", glass))
    svg.add(rect(120, 0, 4, 4, "#ff00ff", opacity=0))
    svg.body[-1] = svg.body[-1].replace("<rect ", '<rect id="hint-hands-shadow-offset-to-south" ', 1)
    write(svg, path_)


# --------------------------------------------------------------------------
# widgets/configuration-icons.svg
# --------------------------------------------------------------------------
def _box(x, y, w, h, col=INK, t=2):
    return (rect(x, y, w, t, col) + rect(x, y + h - t, w, t, col) +
            rect(x, y, t, h, col) + rect(x + w - t, y, t, h, col))


def _bar(x1, y1, x2, y2, col=INK, t=2):
    if x1 == x2:
        return rect(x1, min(y1, y2), t, abs(y2 - y1) + t, col)
    return rect(min(x1, x2), y1, abs(x2 - x1) + t, t, col)


def make_configuration_icons(path_):
    C = INK
    icons = {}
    icons["menu"] = rect(2, 3, 16, 2, C) + rect(2, 9, 16, 2, C) + rect(2, 15, 16, 2, C)
    icons["configure"] = (_bar(2, 6, 18, 6) + _bar(2, 14, 18, 14) +
                          rect(7, 2, 5, 7, C) + rect(11, 10, 5, 7, C))
    icons["rotate"] = (_bar(4, 10, 15, 10) + _bar(14, 4, 14, 10) + _bar(14, 4, 18, 4, C, 2) +
                       path("M 2,10 L 8,5 L 8,15 Z", fill=C))
    icons["move"] = (_bar(10, 3, 10, 17) + _bar(3, 10, 17, 10) +
                     path("M 10,1 L 6,5 L 14,5 Z", fill=C) +
                     path("M 10,19 L 6,15 L 14,15 Z", fill=C) +
                     path("M 1,10 L 5,6 L 5,14 Z", fill=C) +
                     path("M 19,10 L 15,6 L 15,14 Z", fill=C))
    icons["size-vertical"] = (_bar(10, 4, 10, 16) +
                              path("M 10,1 L 6,5 L 14,5 Z", fill=C) +
                              path("M 10,19 L 6,15 L 14,15 Z", fill=C))
    icons["size-horizontal"] = (_bar(4, 10, 16, 10) +
                                path("M 1,10 L 5,6 L 5,14 Z", fill=C) +
                                path("M 19,10 L 15,6 L 15,14 Z", fill=C))
    icons["size-diagonal-tr2bl"] = (_bar(4, 4, 16, 16) +
                                    path("M 17,17 L 9,17 L 17,9 Z", fill=C) +
                                    path("M 3,3 L 11,3 L 3,11 Z", fill=C))
    icons["size-diagonal-tl2br"] = (_bar(4, 16, 16, 4) +
                                    path("M 3,17 L 3,9 L 11,17 Z", fill=C) +
                                    path("M 17,3 L 17,11 L 9,3 Z", fill=C))
    icons["maximize"] = _box(3, 3, 14, 14, C) + rect(5, 5, 10, 2, C)
    icons["unmaximize"] = _box(1, 5, 11, 11, C) + _box(6, 1, 12, 10, C)
    icons["status"] = _box(2, 2, 16, 16, C) + _bar(5, 11, 8, 14) + _bar(8, 14, 15, 7)
    icons["collapse"] = (_box(2, 2, 16, 16, C) + rect(6, 10, 8, 2, C) +
                         path("M 6,9 L 10,5 L 14,9 Z", fill=C))
    icons["return-to-source"] = (_box(2, 2, 16, 16, C) + _bar(6, 10, 14, 10) +
                                 _bar(10, 6, 10, 14))
    icons["restore"] = (_box(2, 2, 16, 16, C) +
                        path("M 6,12 L 14,12 L 14,6 Z", fill=C))
    icons["help"] = (rect(7, 12, 6, 2, C) + rect(7, 15, 6, 2, C) +
                     path("M 6,4 L 14,4 L 16,7 L 12,11 L 8,11 L 8,9 L 11,9 L 13,7 L 12,6 L 8,6 Z", fill=C))
    icons["delete"] = (rect(5, 3, 10, 2, C) + rect(8, 1, 4, 2, C) +
                       _box(4, 6, 12, 12, C) + rect(7, 9, 2, 6, C) + rect(11, 9, 2, 6, C))
    icons["add"] = rect(9, 3, 2, 14, C) + rect(3, 9, 14, 2, C)
    icons["remove"] = rect(3, 9, 14, 2, C)
    icons["filter"] = path("M 3,4 L 17,4 L 12,11 L 12,17 L 8,15 L 8,11 Z", fill=C)
    icons["close"] = (_bar(5, 5, 14, 14) + _bar(14, 5, 5, 14))
    icons["showbackground"] = _box(2, 3, 16, 14, C) + rect(4, 7, 6, 4, LABEL)
    icons["pin"] = (_bar(10, 3, 10, 10) + _bar(6, 5, 14, 5) +
                    path("M 6,10 L 14,10 L 12,13 L 8,13 Z", fill=C) + rect(9, 13, 2, 5, C))
    icons["configure"] = icons["configure"]

    svg = SVG(170, 130)
    for i, (name, content) in enumerate(icons.items()):
        cx = 8 + (i % 5) * 32
        cy = 8 + (i // 5) * 30
        svg.add(g(name, content, transform=f"translate({cx},{cy})"))
    write(svg, path_)


# --------------------------------------------------------------------------
# writer + entry point
# --------------------------------------------------------------------------
def write(svg, path_):
    os.makedirs(os.path.dirname(path_), exist_ok=True)
    with open(path_, "w", encoding="utf-8") as fh:
        fh.write(svg.render())


def build_desktop_theme(root):
    """root = .../plasma/desktoptheme/Materia-UI"""
    w = os.path.join(root, "widgets")
    os.makedirs(w, exist_ok=True)
    make_background(os.path.join(w, "background.svg"))
    make_panel_background(os.path.join(w, "panel-background.svg"))
    make_tooltip(os.path.join(w, "tooltip.svg"))
    make_button(os.path.join(w, "button.svg"))
    make_lineedit(os.path.join(w, "lineedit.svg"))
    make_frame(os.path.join(w, "frame.svg"))
    make_listitem(os.path.join(w, "listitem.svg"))
    make_viewitem(os.path.join(w, "viewitem.svg"))
    make_menubaritem(os.path.join(w, "menubaritem.svg"))
    make_tabbar(os.path.join(w, "tabbar.svg"))
    make_tasks(os.path.join(w, "tasks.svg"))
    make_scrollbar(os.path.join(w, "scrollbar.svg"))
    make_scrollwidget(os.path.join(w, "scrollwidget.svg"))
    make_slider(os.path.join(w, "slider.svg"))
    make_checkmarks(os.path.join(w, "checkmarks.svg"))
    make_radiobutton(os.path.join(w, "radiobutton.svg"))
    make_switch(os.path.join(w, "switch.svg"))
    make_pager(os.path.join(w, "pager.svg"))
    make_plasmoidheading(os.path.join(w, "plasmoidheading.svg"))
    make_toolbar(os.path.join(w, "toolbar.svg"))
    make_arrows(os.path.join(w, "arrows.svg"))
    make_calendar(os.path.join(w, "calendar.svg"))
    make_line(os.path.join(w, "line.svg"))
    make_glowbar(os.path.join(w, "glowbar.svg"))
    make_busywidget(os.path.join(w, "busywidget.svg"))
    make_bar_meter(os.path.join(w, "bar_meter_horizontal.svg"), horizontal=True)
    make_bar_meter(os.path.join(w, "bar_meter_vertical.svg"), horizontal=False)
    make_clock(os.path.join(w, "clock.svg"))
    make_configuration_icons(os.path.join(w, "configuration-icons.svg"))
    make_translucentbackground(os.path.join(w, "translucentbackground.svg"))
    make_dragger(os.path.join(w, "dragger.svg"))

    for sub in ("dialogs", "opaque", "translucent", "solid"):
        make_background(os.path.join(root, sub, "background.svg"))
    make_tooltip(os.path.join(root, "picker.svg"))
    make_tooltip(os.path.join(root, "tooltip.svg"))
