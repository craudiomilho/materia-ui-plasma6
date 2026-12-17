#!/usr/bin/env python3
"""Build the Materia-UI sound theme (FreeDesktop/KDE sound theme spec).

Source: the 9 FF7 menu SFX from https://github.com/bruceblay/materia-ui
(packages/react/sounds/*.mp3), stored in assets/sounds/.  They are converted to
Ogg Vorbis (.oga) and mapped to freedesktop/KDE event names.
Requires ffmpeg.
"""

import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
SRC = os.path.join(ROOT, "assets", "sounds")
OUT = os.path.join(DIST, "sounds", "Materia-UI")
STEREO = os.path.join(OUT, "stereo")

# base sound name -> file in assets/sounds
BASE = {
    "cursor": "cursor.mp3",
    "confirm": "confirm.mp3",
    "cancel": "cancel.mp3",
    "modal-open": "modal-open.mp3",
    "toggle-on": "toggle-on.mp3",
    "toggle-off": "toggle-off.mp3",
    "toast": "toast.mp3",
    "error": "error.mp3",
    "save": "save.mp3",
}

# freedesktop / KDE sound event -> base sound
EVENT_MAP = {
    # cursor blip
    "button-pressed": "cursor",
    "button-pressed-modifier": "cursor",
    "audio-volume-change": "cursor",
    # confirm
    "bell": "confirm",
    "bell-window-system": "confirm",
    "dialog-information": "confirm",
    "dialog-ok": "confirm",
    "dialog-accept": "confirm",
    "complete": "save",
    "completion-rotation": "confirm",
    "completion-partial": "confirm",
    "network-connectivity-established": "confirm",
    "screen-capture": "confirm",
    "camera-shutter": "confirm",
    "alarm-clock-elapsed": "confirm",
    # cancel
    "dialog-cancel": "cancel",
    "window-close": "cancel",
    # modal open
    "dialog-question": "modal-open",
    "window-new": "modal-open",
    "window-open": "modal-open",
    "window-question": "modal-open",
    "media-insert-request": "modal-open",
    "phone-incoming-call": "modal-open",
    # toast / notifications
    "message": "toast",
    "message-new-instant": "toast",
    "message-new-email": "toast",
    "message-contact-in": "toast",
    "message-contact-out": "toast",
    "message-sent-instant": "toast",
    "message-sent": "toast",
    "message-attention": "toast",
    "message-highlight": "toast",
    "window-attention": "toast",
    "battery-low": "toast",
    # toggles
    "window-maximize": "toggle-on",
    "window-unmaximize": "toggle-off",
    "window-minimize": "toggle-off",
    "window-shade": "toggle-off",
    "window-unshade": "toggle-on",
    "device-added": "toggle-on",
    "device-removed": "toggle-off",
    "power-plug": "toggle-on",
    "power-unplug": "toggle-off",
    "battery-full": "toggle-on",
    "service-start": "toggle-on",
    "service-stop": "toggle-off",
    "desktop-logout": "toggle-off",
    "service-logout": "toggle-off",
    # save / success
    "desktop-login": "save",
    "service-login": "save",
    "completion-success": "save",
    "outcome-success": "save",
    "complete-media-burn": "save",
    "game-over-winner": "save",
    "trash-empty": "save",
    "task-complete": "save",
    # error / warning
    "dialog-error": "error",
    "dialog-error-serious": "error",
    "dialog-error-critical": "error",
    "dialog-warning": "error",
    "dialog-warning-auth": "error",
    "completion-fail": "error",
    "outcome-failure": "error",
    "complete-media-error": "error",
    "game-over-loser": "error",
    "battery-caution": "error",
    "network-connectivity-lost": "error",
    "suspend-error": "error",
}

INDEX_THEME = """[Sound Theme]
Name=Materia-UI
Comment=FF7 menu sound effects from materia-ui for KDE Plasma
Inherits=freedesktop
Directories=stereo
Example=theme-demo

[stereo]
OutputProfile=stereo
"""

DEMO_SEQUENCE = ["cursor", "confirm", "save", "cancel"]


def run(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd)}\n{proc.stderr}")


def to_oga(src, dst):
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
         "-c:a", "libvorbis", "-q:a", "5", "-ar", "48000", "-ac", "2", dst])


def build():
    if not shutil.which("ffmpeg"):
        print("!! ffmpeg not found; sound theme skipped")
        return
    if not os.path.isdir(SRC):
        print("!! assets/sounds not found; sound theme skipped")
        return
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(STEREO, exist_ok=True)

    # convert base sounds
    for name, fname in BASE.items():
        to_oga(os.path.join(SRC, fname), os.path.join(STEREO, name + ".oga"))

    # theme-demo medley
    inputs = []
    for name in DEMO_SEQUENCE:
        inputs += ["-i", os.path.join(STEREO, name + ".oga")]
    n = len(DEMO_SEQUENCE)
    filt = "".join(f"[{i}:a]" for i in range(n)) + f"concat=n={n}:v=0:a=1[out]"
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs,
         "-filter_complex", filt, "-map", "[out]",
         "-c:a", "libvorbis", "-q:a", "5", "-ar", "48000", "-ac", "2",
         os.path.join(STEREO, "theme-demo.oga")])

    # map to event names
    for event, base in EVENT_MAP.items():
        shutil.copyfile(os.path.join(STEREO, base + ".oga"),
                        os.path.join(STEREO, event + ".oga"))

    with open(os.path.join(OUT, "index.theme"), "w", encoding="utf-8") as fh:
        fh.write(INDEX_THEME)

    count = len(os.listdir(STEREO))
    print(f"sound theme: {count} .oga files in {OUT}")


if __name__ == "__main__":
    build()
