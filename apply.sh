#!/usr/bin/env bash
# Ativa o tema global Materia-UI na sessão Plasma 6 atual.
set -uo pipefail

DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
THEME="Materia-UI"

if [ ! -d "$DATA/plasma/look-and-feel/$THEME" ]; then
    echo "Materia-UI não está instalado. Rode ./install.sh primeiro." >&2
    exit 1
fi

if command -v fc-cache >/dev/null 2>&1; then
    fc-cache -f "$DATA/fonts/$THEME" >/dev/null 2>&1 || true
fi

echo "==> Aplicando tema global $THEME"
if command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
    plasma-apply-lookandfeel -a "$THEME" || true
fi

# Garante que cada peça seja aplicada mesmo se o look-and-feel falhar em parte
if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
    plasma-apply-colorscheme MateriaUI || true
fi
if command -v plasma-apply-desktoptheme >/dev/null 2>&1; then
    plasma-apply-desktoptheme "$THEME" || true
fi
if command -v plasma-apply-cursortheme >/dev/null 2>&1; then
    plasma-apply-cursortheme "$THEME" || true
fi

# Decoração de janelas (Aurorae) + recarregar KWin
if command -v kwriteconfig6 >/dev/null 2>&1; then
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "__aurorae__svg__${THEME}"
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSize Normal || true
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft M || true
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight IAX || true
    # Tema de sons (SFX do materia-ui)
    kwriteconfig6 --file kdeglobals --group Sounds --key Theme "$THEME"
    kwriteconfig6 --file kdeglobals --group Sounds --key Enable true
    # Fontes (Reactor7) — só se instaladas em ~/.local/share/fonts
    kwriteconfig6 --file kdeglobals --group General --key font "Reactor7,15,-1,5,50,0,0,0,0,0"
    kwriteconfig6 --file kdeglobals --group General --key menuFont "Reactor7,15,-1,5,50,0,0,0,0,0"
    kwriteconfig6 --file kdeglobals --group General --key toolBarFont "Reactor7,15,-1,5,50,0,0,0,0,0"
    kwriteconfig6 --file kdeglobals --group General --key smallestReadableFont "Silkscreen,7,-1,5,50,0,0,0,0,0"
fi
if command -v qdbus6 >/dev/null 2>&1; then
    qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    qdbus6 org.kde.KWin /KWin org.kde.KWin.reloadConfig >/dev/null 2>&1 || true
fi
if command -v dbus-send >/dev/null 2>&1; then
    # avisa o plasmashell para recarregar configurações
    dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:0 int32:0 >/dev/null 2>&1 || true
fi

echo "Pronto! O tema $THEME foi aplicado."
echo "Dica: o tema de sons '$THEME' pode ser testado em Configurações do Sistema > Tema de sons"
echo "(ou: kcmshell6 kcm_soundtheme)."
echo "Dica: o papel de parede 'Materia-UI (Materia Orbs)' está disponível em Configurações da Área de Trabalho."
