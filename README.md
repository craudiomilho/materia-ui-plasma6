# Materia-UI para Plasma 6

Tema completo para o **KDE Plasma 6** inspirado no [materia-ui](https://github.com/bruceblay/materia-ui) — a interface de janelas do *Final Fantasy VII* de 1997: gradiente azul-marinho nos quatro cantos, bisel prateado grosso, rótulos ciano, seleção em azul HP, detalhes em amarelo/vermelho/verde e a fonte pixelada **Reactor7**.

![Prévia do Materia-UI](docs/preview.png)

> A imagem acima é uma prévia ilustrativa montada com os próprios SVGs, fontes e paleta do tema.

## O que está incluído

| Peça | Nome instalado | Onde fica |
|---|---|---|
| Tema global (Look and Feel) | `Materia-UI` | `~/.local/share/plasma/look-and-feel/Materia-UI` |
| Estilo do Plasma (widgets SVG) | `Materia-UI` | `~/.local/share/plasma/desktoptheme/Materia-UI` |
| Esquema de cores | `MateriaUI` | `~/.local/share/color-schemes/MateriaUI.colors` |
| Decoração de janelas (Aurorae) | `Materia-UI` (`__aurorae__svg__Materia-UI`) | `~/.local/share/aurorae/themes/Materia-UI` |
| Cursor da luva PSX | `Materia-UI` | `~/.local/share/icons/Materia-UI` |
| Fontes | Reactor7, Silkscreen, Press Start 2P | `~/.local/share/fonts/Materia-UI` |
| Papel de parede 4K | `Materia-UI (Materia Orbs)` | `~/.local/share/wallpapers/Materia-UI` |
| Tema de sons (SFX FF7) | `Materia-UI` | `~/.local/share/sounds/Materia-UI` |

### Destaques

- **Janelas**: moldura com bisel prateado de 5 px, cantos chanfrados, gradiente azul FF7 e sombra em degraus (estilo pixel art).
- **Decoração Aurorae**: barra de título azul com gradiente vertical, título em Reactor7 com sombra, botões pixelados (fechar fica vermelho no hover, no tom *crimson* do materia-ui), estados ativo/inativo/desativado e versão própria para janelas maximizadas.
- **Estilo Plasma**: fundo de janelas/popups, painel, botões, campos de texto, listas (com a barra ciano de seleção), itens de visualização, abas, tarefas do painel (normal, hover, foco, minimizada, atenção e progresso), barra de rolagem, sliders com o polegar em pixel art, switches, checkboxes/radios, pagers, setas, relógio analógico, medidores (barras HP/MP) e spinner de *materia*.
- **Esquema de cores**: azul-marinho escuro com texto claro, seleção azul HP (`#2444dc`), foco ciano (`#38c8e8`/`#7cf4ff`) e links/alertas nas cores do tema.
- **Fontes**: Reactor7 (texto da interface, menus e barras de título) e Silkscreen (rótulos pequenos). A fonte de terminal (`fixed`) não é alterada.
- **Cursor**: a luva branca do FF7 (`assets/sprites/hand.png`) convertida para XCursor com tamanhos 24/48/72/96 px (nítida em HiDPI) e herança de `breeze_cursors`/`Adwaita` para os demais cursores.
- **Papel de parede**: 3840×2160, fundo azul profundo com estrelas em pixel, anéis e os cinco orbes de materia.
- **Tema de sons**: os 9 SFX de menu do FF7 do repositório [materia-ui](https://github.com/bruceblay/materia-ui) convertidos para Ogg Vorbis (`.oga`) e mapeados para os eventos do freedesktop/KDE — notificações (`toast`), erros/alertas (`error`), confirmação/informação (`confirm`), cancelar/fechar (`cancel`), abrir janela/diálogo (`modal-open`), maximizar/minimizar/dispositivos (`toggle-on`/`toggle-off`), login/sucesso (`save`), clique (`cursor`), além de uma demonstração (`theme-demo`).

## Instalação

Pré-requisitos para **regerar** os arquivos (o `dist/` já vai pronto no repositório): Python 3, `rsvg-convert`, `xcursorgen`, Pillow e numpy.

```bash
# 1) (opcional) regerar dist/ a partir dos geradores
python3 build.py

# 2) instalar no perfil do usuário (não ativa nada)
./install.sh

# 3) ativar o tema global na sessão atual
./apply.sh
```

Sem o passo 1, use direto `./install.sh && ./apply.sh`.

> O `apply.sh` também grava as fontes e a decoração em `kdeglobals`/`kwinrc` e recarrega o KWin. Se algo não atualizar na hora, saia e entre de novo na sessão ou rode `kbuildsycoca6 --noincremental`.

### Papel de parede

O papel de parede é instalado como um pacote separado e não é aplicado automaticamente. Para usá-lo:
**Clique com o botão direito na área de trabalho → Configurar Área de Trabalho → Papel de parede → Materia-UI (Materia Orbs)**.

### Tema de sons

O `apply.sh` já ativa o tema de sons (`kdeglobals → [Sounds] Theme=Materia-UI`). Para trocar, ouvir a demonstração ou desligar os sons de eventos:
**Configurações do Sistema → Tema de sons** (ou `kcmshell6 kcm_soundtheme`). O tema herda `freedesktop` para eventos não mapeados.

| Evento (exemplos) | Som do materia-ui |
|---|---|
| `message-new-instant`, `message`, `window-attention`, `battery-low` | `toast` |
| `dialog-error`, `dialog-warning`, `network-connectivity-lost` | `error` |
| `dialog-information`, `bell`, `dialog-ok` | `confirm` |
| `window-close`, `dialog-cancel` | `cancel` |
| `window-new`, `dialog-question` | `modal-open` |
| `window-maximize`, `device-added`, `power-plug` | `toggle-on` |
| `window-minimize`, `device-removed`, `power-unplug` | `toggle-off` |
| `completion-success`, `desktop-login`, `trash-empty` | `save` |
| `button-pressed`, `audio-volume-change` | `cursor` |

## Reverter / desinstalar

- Para trocar de volta, abra **Configurações do Sistema → Aparência** e escolha outro tema global (por exemplo, *Breeze* ou *Breeze Dark*).
- Para remover os arquivos do tema: `./uninstall.sh`.
- As configurações originais da sessão antes da ativação foram salvas em `config-backup/`; se precisar restaurá-las:

```bash
cp -a config-backup/. ~/.config/
qdbus6 org.kde.KWin /KWin reconfigure
```

(O `install.sh` também guarda versões anteriores dos arquivos do tema em `backup-<data>/`.)

## Estrutura do projeto

```
materia-ui-plasma6/
├── build.py                 # orquestra a geração de dist/
├── install.sh / apply.sh / uninstall.sh
├── tools/
│   ├── svgkit.py            # mini-biblioteca SVG: paleta, frame 9-slice, bevels, pixels
│   ├── theme_plasma.py      # gera os widgets do estilo Plasma
│   ├── theme_aurorae.py     # gera decoration.svg, botões e Materia-UIrc
│   ├── theme_misc.py        # esquema de cores, metadados e defaults do tema global
│   ├── build_wallpaper.py   # gera o SVG do papel de parede
│   ├── build_cursor.py      # gera o tema XCursor a partir do sprite da luva
│   ├── build_sounds.py      # converte os SFX do materia-ui e monta o tema de sons
│   └── make_preview.py      # monta as prévias (preview.png / fullscreenpreview.jpg)
├── assets/                  # fontes (ttf/woff), sprites, SFX (mp3) e licenças originais
├── docs/                    # prévias para o README
└── dist/                    # árvore pronta para instalar
```

## Personalizando

- **Paleta e biséis**: edite as constantes no topo de `tools/svgkit.py` (por exemplo `WIN_TL`, `WIN_TR`, `WIN_BL`, `WIN_BR` para trocar a cor das janelas — os tons *mako*, *crimson*, *amethyst*, *midnight* e *gold* do materia-ui funcionam bem) e rode `python3 build.py`.
- **Esquema de cores**: `tools/theme_misc.py` (constantes `WIN_BG`, `SEL_BG`, `FOCUS`, etc.).
- **Botões e ícones da decoração**: `tools/theme_aurorae.py` (grade `GLYPHS` e paletas `B_PALETTES`).
- **Tamanho das fontes**: `FONT_UI`/`FONT_SMALL` em `tools/theme_misc.py` e as chaves equivalentes em `apply.sh` (padrão: Reactor7 15 pt).
- **Ardour**: como o tema GTK interno do Ardour fixa tamanhos de 6–8 pt herdando a família do sistema, o Reactor7 pode ficar pequeno demais nele. Use `python3 tools/ardour-font-fix.py original` (volta à Noto Sans só nos estilos do Ardour) ou `reactor7` (Reactor7 ~1,25× maior) e `revert` para desfazer — ou ajuste a escala em Preferências → Aparência → “GUI and Font scaling”.

## Créditos e licenças

- Inspirado em [**materia-ui**](https://github.com/bruceblay/materia-ui) (MIT) — sprites, paleta, tokens de design e os efeitos sonoros de menu do FF7 (`packages/react/sounds/`), convertidos para o tema de sons.
- Fonte **Reactor7**, de Caveras (FontStruct) — Creative Commons Attribution-NonCommercial-ShareAlike 3.0 (`assets/fonts/Reactor7-LICENSE.txt`).
- Fontes **Silkscreen** e **Press Start 2P** — SIL Open Font License (`assets/fonts/OFL.txt`).
- Código e SVGs deste tema: MIT (`LICENSE`).
- *Final Fantasy VII* é marca da Square Enix Holdings Co., Ltd. Este é um tema não oficial feito por fãs, sem fins comerciais.
