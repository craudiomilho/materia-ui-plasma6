#!/usr/bin/env bash
# Instala o tema Materia-UI no perfil do usuário (sem ativar).
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIST="$SRC/dist"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
THEME="Materia-UI"

if [ ! -d "$DIST" ]; then
    echo "Pasta dist/ não encontrada. Rode: python3 build.py" >&2
    exit 1
fi

STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$SRC/backup-$STAMP"
mkdir -p "$BACKUP"

backup() { # backup <caminho-relativo-em-DATA>
    local rel="$1"
    if [ -e "$DATA/$rel" ] || [ -L "$DATA/$rel" ]; then
        mkdir -p "$BACKUP/$(dirname "$rel")"
        mv "$DATA/$rel" "$BACKUP/$rel"
        echo "  backup: $rel -> $BACKUP/$rel"
    fi
}

install_file() { # src rel
    local src="$1" rel="$2"
    mkdir -p "$DATA/$(dirname "$rel")"
    backup "$rel"
    cp -a "$src" "$DATA/$rel"
    echo "  ok: $rel"
}

install_dir() { # src rel
    local src="$1" rel="$2"
    mkdir -p "$DATA/$(dirname "$rel")"
    backup "$rel"
    cp -a "$src" "$DATA/$rel"
    echo "  ok: $rel"
}

echo "==> Instalando Materia-UI em $DATA"

install_file "$DIST/color-schemes/MateriaUI.colors" "color-schemes/MateriaUI.colors"
install_dir  "$DIST/plasma/desktoptheme/$THEME" "plasma/desktoptheme/$THEME"
install_dir  "$DIST/plasma/look-and-feel/$THEME" "plasma/look-and-feel/$THEME"
install_dir  "$DIST/aurorae/themes/$THEME" "aurorae/themes/$THEME"
install_dir  "$DIST/fonts/$THEME" "fonts/$THEME"
install_dir  "$DIST/wallpapers/$THEME" "wallpapers/$THEME"
if [ -d "$DIST/sounds/$THEME" ]; then
    install_dir "$DIST/sounds/$THEME" "sounds/$THEME"
fi
if [ -d "$DIST/icons/$THEME" ]; then
    install_dir "$DIST/icons/$THEME" "icons/$THEME"
fi

if command -v fc-cache >/dev/null 2>&1; then
    fc-cache -f "$DATA/fonts/$THEME" >/dev/null 2>&1 || true
fi
if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
fi

echo
echo "Pronto! Para ativar:"
echo "  $SRC/apply.sh"
echo "Para voltar ao tema anterior, selecione-o em Configurações do Sistema > Aparência"
echo "(ou rode: plasma-apply-lookandfeel -a <nome-do-tema-antigo>)"
