"""Color scheme, metadata, look-and-feel defaults for Materia-UI."""

import json
import os

THEME_ID = "Materia-UI"
COLOR_SCHEME = "MateriaUI"

# --------------------------------------------------------------------------
# Color scheme
# --------------------------------------------------------------------------
# RGB tuples
WIN_BG = "5,10,56"
WIN_ALT = "10,16,72"
VIEW_BG = "3,6,31"
VIEW_ALT = "8,13,46"
BTN_BG = "10,20,90"
BTN_ALT = "14,28,112"
SEL_BG = "36,68,220"
SEL_ALT = "28,54,184"
TIP_BG = "0,0,80"
TIP_ALT = "2,4,60"
COMP_BG = "0,0,48"
COMP_ALT = "4,8,64"
HDR_BG = "8,16,96"
HDR_ALT = "5,10,64"
HDRI_BG = "8,12,48"
HDR_ALT_I = "6,9,36"

FG_NORMAL = "240,240,244"
FG_INACTIVE = "143,147,180"
FG_ACTIVE = "124,244,255"
FG_LINK = "124,244,255"
FG_VISITED = "192,140,255"
FG_NEG = "255,90,106"
FG_NEUTRAL = "240,228,66"
FG_POS = "92,228,108"
FOCUS = "56,200,232"
HOVER = "124,244,255"


def _color_set(bg, alt, fg_focus=FOCUS, fg_hover=HOVER,
               fg_normal=FG_NORMAL, fg_inactive=FG_INACTIVE,
               fg_active=FG_ACTIVE, fg_link=FG_LINK, fg_visited=FG_VISITED,
               fg_neg=FG_NEG, fg_neutral=FG_NEUTRAL, fg_pos=FG_POS):
    return f"""BackgroundAlternate={alt}
BackgroundNormal={bg}
DecorationFocus={fg_focus}
DecorationHover={fg_hover}
ForegroundActive={fg_active}
ForegroundInactive={fg_inactive}
ForegroundLink={fg_link}
ForegroundNegative={fg_neg}
ForegroundNeutral={fg_neutral}
ForegroundNormal={fg_normal}
ForegroundPositive={fg_pos}
ForegroundVisited={fg_visited}
"""


def color_scheme_text():
    parts = []
    parts.append("""[ColorEffects:Disabled]
Color=40,44,78
ColorAmount=0.15
ColorEffect=1
ContrastAmount=0.6
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=90,96,140
ColorAmount=0.05
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0
""")
    parts.append("[Colors:Button]\n" + _color_set(BTN_BG, BTN_ALT))
    parts.append("[Colors:Complementary]\n" + _color_set(COMP_BG, COMP_ALT))
    parts.append("[Colors:Header]\n" + _color_set(HDR_BG, HDR_ALT))
    parts.append("[Colors:Header][Inactive]\n" + _color_set(
        HDRI_BG, HDR_ALT_I, fg_normal="206,210,232", fg_inactive="128,132,166"))
    parts.append("[Colors:Selection]\n" + _color_set(
        SEL_BG, SEL_ALT, fg_normal="255,255,255", fg_inactive="196,204,255"))
    parts.append("[Colors:Tooltip]\n" + _color_set(
        TIP_BG, TIP_ALT, fg_inactive="160,164,200"))
    parts.append("[Colors:View]\n" + _color_set(VIEW_BG, VIEW_ALT))
    parts.append("[Colors:Window]\n" + _color_set(WIN_BG, WIN_ALT))
    parts.append(f"""[General]
ColorScheme={COLOR_SCHEME}
Name={COLOR_SCHEME}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={WIN_BG}
activeBlend={WIN_BG}
activeForeground={FG_NORMAL}
inactiveBackground=12,16,44
inactiveBlend=12,16,44
inactiveForeground={FG_INACTIVE}
""")
    return "\n".join(parts)


# --------------------------------------------------------------------------
# Desktop theme metadata
# --------------------------------------------------------------------------
def desktoptheme_metadata():
    return json.dumps({
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {
            "Authors": [{"Name": "Materia-UI"}],
            "Category": "",
            "Description": "Materia-UI — 1997 PSX FF7 Plasma style (dark navy windows, silver bevels, cyan labels)",
            "EnabledByDefault": True,
            "Id": THEME_ID,
            "License": "MIT",
            "Name": THEME_ID,
            "Version": "1.0.0",
            "Website": "https://github.com/bruceblay/materia-ui",
        },
        "X-Plasma-API": "5.0",
    }, indent=4, ensure_ascii=False) + "\n"


DESKTOPTHEME_PLASMARC = """[ContrastEffect]
enabled=true
contrast=0.42
saturation=1.35

[BlurBehindEffect]
enabled=true
"""


# --------------------------------------------------------------------------
# Look and feel
# --------------------------------------------------------------------------
def lookandfeel_metadata():
    return json.dumps({
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Name": "Materia-UI"}],
            "Category": "",
            "Description": "Materia-UI — tema global inspirado no materia-ui (FF7 PSX): janelas azuis com bisel prateado, seleções ciano, fonte Reactor7 e decoração de janelas Aurorae.",
            "EnabledByDefault": True,
            "Id": THEME_ID,
            "License": "MIT",
            "Name": THEME_ID,
            "Version": "1.0.0",
            "Website": "https://github.com/bruceblay/materia-ui",
        },
    }, indent=4, ensure_ascii=False) + "\n"


LNF_METADATA_DESKTOP = f"""[Desktop Entry]
Comment=Tema global inspirado no materia-ui (FF7 PSX)
Name={THEME_ID}
Encoding=UTF-8
Type=Service
X-KDE-ServiceTypes=Plasma/LookAndFeel
X-KDE-PluginInfo-Author=Materia-UI
X-KDE-PluginInfo-Name={THEME_ID}
X-KDE-PluginInfo-Version=1.0.0
X-KDE-PluginInfo-License=MIT
X-KDE-PluginInfo-EnabledByDefault=true
X-KDE-PluginInfo-Category=Plasma Look And Feel
"""

FONT_UI = "Reactor7,15,-1,5,50,0,0,0,0,0"
FONT_SMALL = "Silkscreen,7,-1,5,50,0,0,0,0,0"

LNF_DEFAULTS = f"""[kdeglobals][General]
ColorScheme={COLOR_SCHEME}
font={FONT_UI}
menuFont={FONT_UI}
toolBarFont={FONT_UI}
smallestReadableFont={FONT_SMALL}

[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][Sounds]
Theme={THEME_ID}
Enable=true

[plasmarc][Theme]
name={THEME_ID}

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{THEME_ID}

[kcminputrc][Mouse]
cursorTheme={THEME_ID}
"""


def lookandfeel_defaults_full():
    return LNF_DEFAULTS


def build_misc(dist):
    cs = os.path.join(dist, "color-schemes")
    os.makedirs(cs, exist_ok=True)
    with open(os.path.join(cs, f"{COLOR_SCHEME}.colors"), "w", encoding="utf-8") as fh:
        fh.write(color_scheme_text())

    dtt = os.path.join(dist, "plasma", "desktoptheme", THEME_ID)
    os.makedirs(dtt, exist_ok=True)
    with open(os.path.join(dtt, "metadata.json"), "w", encoding="utf-8") as fh:
        fh.write(desktoptheme_metadata())
    with open(os.path.join(dtt, "plasmarc"), "w", encoding="utf-8") as fh:
        fh.write(DESKTOPTHEME_PLASMARC)

    lnf = os.path.join(dist, "plasma", "look-and-feel", THEME_ID)
    os.makedirs(os.path.join(lnf, "contents", "previews"), exist_ok=True)
    with open(os.path.join(lnf, "metadata.json"), "w", encoding="utf-8") as fh:
        fh.write(lookandfeel_metadata())
    with open(os.path.join(lnf, "contents", "defaults"), "w", encoding="utf-8") as fh:
        fh.write(lookandfeel_defaults_full())
