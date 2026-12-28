#!/usr/bin/env python3
"""Build the player cards: python3 tools/build_cards.py [adventure number] [card numbers]

Reads the read-aloud texts in illustration_prompts.md and the pictures in player_cards/art.
For example, "1 4 5" makes the images of cards 4 and 5 of Adventure 1. With no numbers it makes everything.
The PDF always holds all the cards. A card without a picture gets only its text, and no image.
Needs only Python 3 and Google Chrome (or set CHROME).
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from build import ROOT, chrome_path, write_pdf

WIDTH = 1536
CSS = """
* { box-sizing: border-box; margin: 0; }
.card { background: #fff5df; font-size: 40px; }
.card img { display: block; width: 100%; aspect-ratio: 2; }
.text { padding: 1.55em 1.8em .8em; }
.text p { margin-bottom: .75em; }
.en { color: #211f1b; font: 1em/1.45 Georgia, "Liberation Serif", serif; border-bottom: .05em solid #c9ad70; }
.ja { color: #17342d; font: .85em/1.85 "Hiragino Sans", "Noto Sans CJK JP", sans-serif; padding-top: .55em; }
"""


def paragraphs(text):
    return "".join("<p>" + re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(p.strip(), quote=False)) + "</p>"
                   for p in text.strip().split("\n\n"))


def cards(folder):
    source = (folder / "illustration_prompts.md").read_text(encoding="utf-8")
    found = re.findall(r"^## (\d+)\..*?GM read-aloud — English\n(.*?)\nGM読み上げ文 — 日本語\n(.*?)\n```", source, re.S | re.M)
    for number, en, ja in found:
        picture = folder / f"player_cards/art/{int(number):02}.png"
        image = f'<img src="{picture.as_uri()}">' if picture.exists() else ""
        yield int(number), bool(image), (f'<div class="card">{image}<div class="text"><div class="en">{paragraphs(en)}</div>'
                            f'<div class="ja" lang="ja">{paragraphs(ja)}</div></div></div>')


def page(css, body):
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>{CSS}{css}</style></head><body>{body}</body></html>'


def chrome(tmp, *options):
    return subprocess.run([chrome_path(), "--headless", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                           f"--user-data-dir={tmp}/profile", *options], check=True, capture_output=True, timeout=120)


def write_png(content, target):
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp, "card.html")
        measure = "<script>onload = () => document.body.dataset.height = Math.ceil(document.querySelector('.card').getBoundingClientRect().height)</script>"
        # A fixed width, because Chrome can measure the page in a window of zero width.
        source.write_text(page(f"body {{ background: #fff5df; }} .card {{ width: {WIDTH}px; }}", content + measure), encoding="utf-8")
        dom = chrome(tmp, f"--window-size={WIDTH},3000", "--virtual-time-budget=3000", "--dump-dom", source.as_uri()).stdout.decode("utf-8")
        height = re.search(r'data-height="(\d+)"', dom)[1]
        # Chrome may keep part of the window for itself, so the page background matches the card.
        chrome(tmp, f"--window-size={WIDTH},{height}", f"--screenshot={target}", source.as_uri())
    print("built", target.relative_to(ROOT))


if __name__ == "__main__":
    numbers = [int(n) for n in sys.argv[1:]]
    pdf_css = "@page { size: A4; margin: 14mm; } .card { font-size: 14pt; border-radius: 3mm; overflow: hidden; break-after: page; }"
    for prompts in sorted(ROOT.glob("scenarios/*/illustration_prompts.md")):
        folder = prompts.parent
        if numbers and int(folder.name[:2]) != numbers[0]:
            continue
        everything = list(cards(folder))
        for number, has_picture, content in everything:
            if has_picture and (not numbers[1:] or number in numbers[1:]):
                target = folder / f"player_cards/cards/{number:02}.png"
                target.parent.mkdir(parents=True, exist_ok=True)
                write_png(content, target)
        write_pdf(page(pdf_css, "".join(content for _, _, content in everything)), folder.relative_to(ROOT) / "player_cards_en_ja.pdf")
