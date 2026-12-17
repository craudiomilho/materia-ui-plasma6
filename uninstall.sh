#!/usr/bin/env bash
# Remove o tema Materia-UI do perfil do usuário.
set -euo pipefail

DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
THEME="Materia-UI"

rm -rf "$DATA/color-schemes/MateriaUI.colors" \
       "$DATA/plasma/desktoptheme/$THEME" \
       "$DATA/plasma/look-and-feel/$THEME" \
       "$DATA/aurorae/themes/$THEME" \
       "$DATA/fonts/$THEME" \
       "$DATA/wallpapers/$THEME" \
       "$DATA/sounds/$THEME" \
       "$DATA/icons/$THEME"

if command -v fc-cache >/dev/null 2>&1; then
    fc-cache -f >/dev/null 2>&1 || true
fi
if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
fi

echo "Tema $THEME removido de $DATA"
echo "Se ele estava ativo, escolha outro tema em Configurações do Sistema > Aparência."
