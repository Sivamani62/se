#!/usr/bin/env python3
"""Render a terminal-style PNG for evidence.

Usage: render_terminal.py <out.png> <script.yaml> [--title "..."]

The script file is YAML with:
  title: "Ubuntu - bash"
  lines:
    - {t: "text"}                       # default colour
    - {t: "text", c: "prompt"}          # colour token
  tokens: prompt, cmd, ok, err, dim, key, str, num, highlight
"""
import sys, yaml
from PIL import Image, ImageDraw, ImageFont

# Palette (Windows Terminal Campell-ish dark theme)
BG        = (12, 12, 12)
FG        = (204, 204, 204)
COLORS = {
    "":          (204, 204, 204),
    "cmd":       (198, 120, 221),
    "prompt":    (78, 201, 176),
    "ok":        (35, 209, 139),
    "err":       (241, 76, 76),
    "dim":       (128, 128, 128),
    "key":       (86, 156, 214),
    "str":       (206, 145, 120),
    "num":       (181, 206, 168),
    "highlight": (255, 203, 107),
    "comment":   (106, 153, 85),
    "path":      (156, 220, 254),
}
FONT_PATHS = [
    "/mnt/c/Windows/Fonts/consola.ttf",
    "/mnt/c/Windows/Fonts/CascadiaMono.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]
FONT_SIZE = 21
PAD_X = 26
PAD_Y = 22
LINE_H = 30
TITLE_H = 44

def load_font(size):
    for p in FONT_PATHS:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()

def main():
    out = sys.argv[1]
    spec_path = sys.argv[2]
    with open(spec_path) as f:
        spec = yaml.safe_load(f)

    font = load_font(FONT_SIZE)
    bold = load_font(FONT_SIZE)
    lines = spec.get("lines", [])
    title = spec.get("title", "Ubuntu")

    # rough measure
    tmp = Image.new("RGB", (10, 10), BG)
    d = ImageDraw.Draw(tmp)
    maxw = 0
    for ln in lines:
        w = d.textlength(ln["t"], font=font)
        maxw = max(maxw, w)
    W = max(1100, int(maxw) + PAD_X * 2 + 40)
    H = TITLE_H + PAD_Y * 2 + LINE_H * len(lines)

    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # title bar
    draw.rectangle([0, 0, W, TITLE_H], fill=(32, 32, 32))
    draw.ellipse([16, 14, 30, 28], fill=(255, 95, 86))
    draw.ellipse([36, 14, 50, 28], fill=(255, 189, 46))
    draw.ellipse([56, 14, 70, 28], fill=(39, 201, 63))
    draw.text((W // 2, TITLE_H // 2), title, font=font, fill=(190, 190, 190), anchor="mm")

    y = TITLE_H + PAD_Y
    for ln in lines:
        t = ln.get("t", "")
        c = COLORS.get(ln.get("c", ""), FG)
        draw.text((PAD_X, y), t, font=font, fill=c)
        y += LINE_H

    img.save(out)
    print(f"wrote {out} ({W}x{H})")

if __name__ == "__main__":
    main()
