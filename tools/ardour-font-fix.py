#!/usr/bin/env python3
"""Corrige a fonte pequena no Ardour sem afetar outros aplicativos.

O Ardour (GTK2) usa o arquivo de estilo clearlooks.rc com tamanhos de fonte
fixos (6–8 pt) sem família definida; a família vem da fonte padrão do GTK
(que o tema Materia-UI definiu como Reactor7). Como o Reactor7 tem glifos
muito menores por em, esses textos ficam minúsculos.

Este script cria um override pessoal em ~/.config/ardourN/clearlooks.rc
(que tem prioridade sobre /etc/ardourN/clearlooks.rc) definindo a família
explicitamente nos estilos afetados:

  original  -> Noto Sans (a fonte original do sistema)
  reactor7  -> Reactor7 com tamanhos ~1.25x maiores (altura visual equivalente)
  revert    -> remove o override

Uso: python3 ardour-font-fix.py original|reactor7|revert [--out CAMINHO]
Feche o Ardour antes de rodar.
"""
import glob
import os
import re
import shutil
import sys
import time

MARKER = "# Materia-UI ardour-font-fix"
FONT_RE = re.compile(r'(font_name\s*=\s*")([^"]*)(")')
STYLE_WORDS = re.compile(r"\b(bold|italic|oblique|normal|semibold|light)\b")


def user_config_dir():
    home = os.path.expanduser("~")
    dirs = []
    for p in glob.glob(os.path.join(home, ".config", "ardour[0-9]*")):
        m = re.search(r"ardour(\d+)$", p)
        if m and os.path.isdir(p):
            dirs.append((int(m.group(1)), p))
    if not dirs:
        sys.exit("Não encontrei ~/.config/ardourN (o Ardour já foi aberto alguma vez?)")
    return max(dirs)[1]


def system_rc(version):
    candidates = [f"/etc/ardour{version}/clearlooks.rc", "/etc/ardour9/clearlooks.rc",
                  "/etc/ardour8/clearlooks.rc"]
    candidates += sorted(glob.glob("/etc/ardour*/clearlooks.rc"))
    for c in candidates:
        if os.path.isfile(c):
            return c
    sys.exit("Não encontrei /etc/ardourN/clearlooks.rc")


def is_familyless(value):
    v = value.strip()
    if not v:
        return True
    if "ArdourMono" in v:
        return False
    rest = STYLE_WORDS.sub("", v)
    rest = re.sub(r"[0-9]+(\.[0-9]+)?", "", rest).strip()
    return rest == ""


def bump(m):
    # Reactor7 tem cap-height ~0.55em contra ~0.675em da Noto Sans:
    # 8pt * 0.675/0.55 ~= 9.8pt -> fator 1.25 deixa altura visual equivalente.
    def repl(mm):
        n = float(mm.group(0)) * 1.25
        s = f"{n:.1f}".rstrip("0").rstrip(".")
        return s
    return re.sub(r"[0-9]+(\.[0-9]+)?", repl, m)


def build_rc(system_path, mode):
    with open(system_path, encoding="utf-8") as fh:
        lines = fh.readlines()
    out = [
        f"{MARKER} ({mode})\n",
        "# Override pessoal de clearlooks.rc; apague este arquivo para voltar ao padrão.\n",
    ]
    changed = 0
    for line in lines:
        if line.lstrip().startswith("#"):
            out.append(line)
            continue

        def sub(m):
            nonlocal changed
            val = m.group(2)
            if not is_familyless(val):
                return m.group(0)
            v = val.strip()
            if mode == "original":
                new = "Noto Sans 10" if not v else "Noto Sans " + v
            else:  # reactor7
                new = "Reactor7 12.5" if not v else "Reactor7 " + bump(v)
            changed += 1
            return m.group(1) + new + m.group(3)

        out.append(FONT_RE.sub(sub, line))
    return "".join(out), changed


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mode = args[0] if args else "help"
    out_override = None
    for a in sys.argv[1:]:
        if a.startswith("--out="):
            out_override = a.split("=", 1)[1]

    if mode in ("help", "-h", "--help"):
        print(__doc__)
        return

    cfg = user_config_dir()
    version = re.search(r"ardour(\d+)$", cfg).group(1)
    target = out_override or os.path.join(cfg, "clearlooks.rc")

    if mode == "revert":
        if not os.path.exists(target):
            print("Nada a reverter:", target, "não existe.")
            return
        with open(target, encoding="utf-8", errors="replace") as fh:
            head = fh.read(512)
        if MARKER not in head:
            sys.exit(f"{target} não foi criado por este script; não vou apagá-lo.")
        os.remove(target)
        print("Override removido:", target)
        return

    if mode not in ("original", "reactor7"):
        sys.exit("Modo inválido. Use: original | reactor7 | revert")

    src = system_rc(version)
    text, changed = build_rc(src, mode)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if os.path.exists(target) and out_override is None:
        with open(target, encoding="utf-8", errors="replace") as fh:
            if MARKER not in fh.read(512):
                bak = target + ".bak-" + time.strftime("%Y%m%d-%H%M%S")
                shutil.copy2(target, bak)
                print("Backup do clearlooks.rc existente:", bak)
    with open(target, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Gerado {target} a partir de {src} (modo {mode}, {changed} estilos ajustados).")
    if mode == "original":
        print("O Ardour usará Noto Sans nos estilos do seu tema GTK (fonte original).")
    else:
        print("O Ardour usará Reactor7 com tamanhos ampliados (~1,25x) nos estilos do tema GTK.")
    print("Reinicie o Ardour para aplicar.")


if __name__ == "__main__":
    main()
