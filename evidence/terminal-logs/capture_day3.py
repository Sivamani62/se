#!/usr/bin/env python3
"""Capture Day-3 evidence as terminal-style PNGs from real command output.

The images are generated from the actual stdout/stderr of the commands below,
so each screenshot reflects the live target at http://127.0.0.1:8081.

Usage (from ~/se-engagement):
    .venv/bin/python evidence/terminal-logs/capture_day3.py
"""

from __future__ import annotations

import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence"
LOGS = EVIDENCE / "terminal-logs"
MAX_LINE = 145

BG = (12, 12, 12)
FG = (204, 204, 204)
COLORS = {
    "": (204, 204, 204),
    "cmd": (198, 120, 221),
    "prompt": (78, 201, 176),
    "ok": (35, 209, 139),
    "err": (241, 76, 76),
    "dim": (128, 128, 128),
    "key": (86, 156, 214),
    "str": (206, 145, 120),
    "num": (181, 206, 168),
    "highlight": (255, 203, 107),
    "comment": (106, 153, 85),
    "path": (156, 220, 254),
}
FONT_PATHS = [
    "/mnt/c/Windows/Fonts/consola.ttf",
    "/mnt/c/Windows/Fonts/CascadiaMono.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]
FONT_SIZE = 20
PAD_X = 26
PAD_Y = 22
LINE_H = 28
TITLE_H = 44


def load_font(size: int):
    for path in FONT_PATHS:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def color_for(line: str) -> str:
    stripped = line.strip()
    if stripped.startswith("$ "):
        return "cmd"
    if stripped.startswith("=====") or stripped.startswith("###"):
        return "highlight"
    if stripped.startswith("[+]"):
        return "ok"
    if stripped.startswith("Disallow:"):
        return "key"
    if stripped.startswith(("Author", "Creator", "Producer", "Last Modified By", "Company", "Title", "Keywords")):
        return "key"
    if "Marcus Webb" in line or "Cascade" in line or "Alpine" in line or "Kestrel" in line:
        return "highlight"
    if stripped.startswith("nharper-adm:") or stripped.startswith("$2") or "M3rid1" in line:
        return "ok"
    return ""


def wrap(line: str) -> list[str]:
    line = line.expandtabs(4)
    if len(line) <= MAX_LINE:
        return [line]
    indent = len(line) - len(line.lstrip())
    subsequent = " " * min(indent, 8)
    wrapped = textwrap.wrap(
        line,
        width=MAX_LINE,
        subsequent_indent=subsequent,
        break_long_words=True,
        break_on_hyphens=False,
        replace_whitespace=False,
        drop_whitespace=False,
    )
    return wrapped or [""]


def run_command(command: str) -> str:
    proc = subprocess.run(
        ["bash", "-lc", command],
        cwd=str(ROOT),
        text=True,
        capture_output=True,
        timeout=120,
    )
    return (proc.stdout or "") + (proc.stderr or "")


def build_lines(commands: list[str]) -> list[dict]:
    lines: list[dict] = []
    for command in commands:
        lines.append({"t": f"$ {command}", "c": "cmd"})
        output = run_command(command).rstrip("\n")
        if not output:
            lines.append({"t": "", "c": "dim"})
            continue
        for raw in output.splitlines():
            for part in wrap(raw):
                lines.append({"t": part, "c": color_for(part)})
        lines.append({"t": "", "c": ""})
    if lines and lines[-1]["t"] == "":
        lines.pop()
    return lines


def render_png(out_path: Path, title: str, lines: list[dict]) -> None:
    font = load_font(FONT_SIZE)
    tmp = Image.new("RGB", (10, 10), BG)
    draw = ImageDraw.Draw(tmp)
    max_width = max((draw.textlength(ln["t"], font=font) for ln in lines), default=0)
    width = max(1150, int(max_width) + PAD_X * 2 + 40)
    height = TITLE_H + PAD_Y * 2 + LINE_H * len(lines)

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, TITLE_H], fill=(32, 32, 32))
    draw.ellipse([16, 14, 30, 28], fill=(255, 95, 86))
    draw.ellipse([36, 14, 50, 28], fill=(255, 189, 46))
    draw.ellipse([56, 14, 70, 28], fill=(39, 201, 63))
    draw.text((width // 2, TITLE_H // 2), title, font=font, fill=(190, 190, 190), anchor="mm")

    y = TITLE_H + PAD_Y
    for line in lines:
        draw.text((PAD_X, y), line["t"], font=font, fill=COLORS.get(line.get("c", ""), FG))
        y += LINE_H

    img.save(out_path)
    print(f"wrote {out_path} ({width}x{height}, {len(lines)} lines)")


ITEMS = [
    {
        "out": "day3-01-http-headers.png",
        "title": "Day 3 — HTTP response headers — Meridian target",
        "commands": [
            "curl -sS -D - -o /dev/null http://127.0.0.1:8081/ | sed -n '1,25p'",
        ],
    },
    {
        "out": "day3-02-hidden-paths.png",
        "title": "Day 3 — robots.txt / sitemap.xml / status.html",
        "commands": [
            "echo '===== robots.txt ====='; cat osint/robots.txt",
            "echo '===== sitemap.xml ====='; cat osint/sitemap.xml",
            "echo '===== status.html ====='; cat osint/status.html",
        ],
    },
    {
        "out": "day3-03-pdf-metadata.png",
        "title": "Day 3 — exiftool — document metadata identities",
        "commands": [
            "exiftool -Title -Author -Creator -Producer -LastModifiedBy -Company osint/report.pdf",
            "exiftool -Title -Author -Creator -Producer -LastModifiedBy -Company osint/documents/jd-sre.pdf osint/documents/jd-finance-analyst.pdf",
        ],
    },
    {
        "out": "day3-04-recon-py-output.png",
        "title": "Day 3 — recon.py — 5 targets + excluded list",
        "commands": [
            "cd ~/se-engagement/osint && ~/se-engagement/.venv/bin/python recon.py",
            "cat ~/se-engagement/osint/targets.json",
        ],
    },
    {
        "out": "day3-05-homepage-source.png",
        "title": "Day 3 — homepage source — meta tags + developer comments",
        "commands": [
            "grep -nE 'name=\"(generator|author)\"|<!-- (TODO|BUILD)' osint/index-source.html",
        ],
    },
    {
        "out": "day3-06-about-page.png",
        "title": "Day 3 — about.html — CFO + vendors + technology",
        "commands": [
            "grep -nE 'Marcus Webb|Cascade|Alpine|Kestrel|Microsoft 365|Okta|Confluence|GitLab' osint/about.html",
        ],
    },
    {
        "out": "day3-07-status-page.png",
        "title": "Day 3 — status.html — internal hosts + decoded credential",
        "commands": [
            "grep -ohE '([A-Za-z0-9-]+\\.)*target\\.se-lab\\.test' osint/status.html osint/config.php.bak osint/dashboard.json osint/git-config.txt osint/sitemap.xml | sort -u | nl",
            "echo '===== decoded base64 debug token ====='; grep -oP 'debug-token\\(base64\\): \\K[A-Za-z0-9+/=]+' osint/status.html | base64 -d; echo",
        ],
    },
    {
        "out": "day3-08-config-backup.png",
        "title": "Day 3 — config.php.bak — database password + admin hashes",
        "commands": [
            "cat osint/config.php.bak",
        ],
    },
    {
        "out": "day3-09-dashboard.png",
        "title": "Day 3 — monitoring/dashboard.json — logins + network segments",
        "commands": [
            "python3 -m json.tool osint/dashboard.json",
        ],
    },
    {
        "out": "day3-10-git-repo.png",
        "title": "Day 3 — exposed .git — commit log + contributor e-mails",
        "commands": [
            "curl -s http://127.0.0.1:8081/deploy/.git/logs/HEAD",
            "echo '===== .git/config remote ====='; cat osint/git-config.txt",
        ],
    },
]


def main() -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    for item in ITEMS:
        lines = build_lines(item["commands"])
        out_path = EVIDENCE / item["out"]
        render_png(out_path, item["title"], lines)

        transcript = "\n".join(line["t"] for line in lines) + "\n"
        (LOGS / (out_path.stem + ".txt")).write_text(transcript, encoding="utf-8")

    print("done")


if __name__ == "__main__":
    main()
