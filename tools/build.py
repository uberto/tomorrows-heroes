#!/usr/bin/env python3
"""Build the PDFs from the text sources: python3 tools/build.py

Needs only Python 3, Google Chrome (or set CHROME) and the Noto Sans CJK JP and Noto Serif fonts.
Handles just the Markdown these books use: headings, paragraphs, lists, tables, > boxes, **bold**, <br>.
"""
import html
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COPYRIGHT = "© 2026 Uberto Barbini · CC BY 4.0 · creativecommons.org/licenses/by/4.0"
JAPANESE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")


def inline(text):
    """Escape a line, apply bold, and mark each <br>-separated part that is mostly Japanese."""
    parts = []
    for part in text.split("<br>"):
        out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(part.strip(), quote=False))
        japanese = len(JAPANESE.findall(part)) > len(re.findall(r"[A-Za-z]", part))
        parts.append(f'<span lang="ja">{out}</span>' if japanese else out)
    return "<br>".join(parts)


def furigana(text):
    """Turn {漢字|かんじ} into kanji with its reading above."""
    return re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", r"<ruby>\1<rt>\2</rt></ruby>", text)


def cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def map_svg(rows):
    """Draw a dungeon map from text, one character per square.

    #  rock       .  floor     ~  water      + door   ? secret door
    <> stairs     @  grate     *  something to find   % armour   o pillar
    1-9 places    A-Z traps    a-n people and things
    """
    size, out, over = 20, [], []
    at = lambda x, y: rows[y][x] if 0 <= y < len(rows) and 0 <= x < len(rows[y]) else "#"
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "#":
                continue
            px, py = x * size, y * size
            cx, cy = px + size / 2, py + size / 2
            out.append(f'<rect x="{px}" y="{py}" width="{size}" height="{size}" fill="{"#cfe3ee" if c == "~" else "#fff"}" stroke="#c9c9c9" stroke-width=".7"/>')
            for dx, dy, line in ((0, -1, (px, py, px + size, py)), (0, 1, (px, py + size, px + size, py + size)),
                                 (-1, 0, (px, py, px, py + size)), (1, 0, (px + size, py, px + size, py + size))):
                if at(x + dx, y + dy) == "#":
                    over.append('<line x1="{}" y1="{}" x2="{}" y2="{}" stroke="#222" stroke-width="2.6" stroke-linecap="round"/>'.format(*line))
                elif c != "~" and at(x + dx, y + dy) == "~":
                    over.append('<line x1="{}" y1="{}" x2="{}" y2="{}" stroke="#4d86a3" stroke-width="2"/>'.format(*line))
            label = lambda color="#fff", dy=4.6, text=c: f'<text x="{cx}" y="{cy + dy}" fill="{color}" font-size="13" font-weight="700" text-anchor="middle">{text}</text>'
            across = at(x - 1, y) != "#" or at(x + 1, y) != "#"
            if c == "~":
                over.append(f'<path d="M{px + 4} {cy} q3 -4 6 0 t6 0" fill="none" stroke="#7fa9c0" stroke-width="1.2"/>')
            elif c in "+?":
                w, h = (14, 16) if c == "?" else (8, size) if across else (size, 8)
                over.append(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" fill="{"#8a5a2b" if c == "+" else "#fff"}" stroke="#222" stroke-width="1.6"/>')
                if c == "?":
                    over.append(label("#b3261e", text="S"))
            elif c in "<>":
                over += [f'<line x1="{px + 3}" y1="{py + k}" x2="{px + size - 3}" y2="{py + k}" stroke="#555" stroke-width="1.6"/>' for k in (3, 8, 13, 18)]
            elif c == "@":
                over += [f'<path d="M{px + k} {py + 3} v14 M{px + 3} {py + k} h14" stroke="#222" stroke-width="1.6"/>' for k in (4, 10, 16)]
            elif c == "*":
                points = " ".join(f"{cx + r * math.sin(i * math.pi / 5):.1f},{cy - r * math.cos(i * math.pi / 5):.1f}" for i, r in enumerate([8, 3.4] * 5))
                over.append(f'<polygon points="{points}" fill="#e0a100" stroke="#222"/>')
            elif c == "%":
                over.append(f'<path d="M{cx - 6} {cy + 7} v-7 a6 7 0 0 1 12 0 v7 z" fill="#9aa3ad" stroke="#222" stroke-width="1.2"/><path d="M{cx - 4} {cy} h8" stroke="#222" stroke-width="2"/>')
            elif c == "o":
                over.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="#222"/>')
            elif c.isdigit() or c.isupper():
                over += [f'<circle cx="{cx}" cy="{cy}" r="9.3" fill="{"#1f3557" if c.isdigit() else "#b3261e"}"/>', label()]
            elif c.islower():
                over += [f'<rect x="{px + 1.5}" y="{py + 1.5}" width="17" height="17" rx="2" fill="#666"/>', label()]
    width, height = max(map(len, rows)) * size, len(rows) * size
    return (f'<svg class="map" viewBox="-2 -2 {width + 4} {height + 4}" xmlns="http://www.w3.org/2000/svg">'
            f'<rect x="-2" y="-2" width="{width + 4}" height="{height + 4}" fill="#dcd6ca"/>{"".join(out + over)}</svg>')


def markdown(text, before_first_section=True):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        first = lines[0]
        if first.startswith("<!--"):
            continue
        if heading := re.match(r"(#+) (.*)", first):
            level = len(heading[1])
            title = inline(heading[2])
            if level == 1:
                title = "{}<span>{}</span>".format(*title.split(" / ", 1))
            else:
                before_first_section = False
            out.append(f"<h{level}>{title}</h{level}>")
        elif first == "---":
            out.append('<div class="newpage"></div>')
        elif first == "```map":
            out.append(map_svg(lines[1:-1]))
        elif first.startswith(">"):
            out.append("<blockquote>" + markdown("\n".join(re.sub(r"^> ?", "", l) for l in lines), False) + "</blockquote>")
        elif first.startswith("|"):
            head = "".join(f"<th>{inline(c)}</th>" for c in cells(first))
            rows = ["".join(f"<td>{inline(c)}</td>" for c in cells(l)) for l in lines[2:]]
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>" + "".join(f"<tr>{r}</tr>" for r in rows) + "</tbody></table>")
        elif re.match(r"- |\d+\. ", first):
            tag = "ul" if first.startswith("- ") else "ol"
            items = "".join("<li>" + inline(re.sub(r"^(- |\d+\. )", "", l)) + "</li>" for l in lines)
            out.append(f"<{tag}>{items}</{tag}>")
        else:
            title = ' class="title"' if before_first_section and first.startswith("**") and len(lines) == 1 else ""
            out.append(f"<p{title}>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def book(source, title, kind, running_head):
    body = markdown((ROOT / source).read_text(encoding="utf-8"))
    page = (f'@page {{ size: A4; margin: 15mm 15mm 13mm; @top-right {{ content: "{running_head}"; font: 7.5pt "Noto Sans CJK JP"; color: #666; }} '
            f'@bottom-left {{ content: "{COPYRIGHT}"; font: 7pt "Noto Sans CJK JP"; color: #666; }} '
            '@bottom-right { content: counter(page); font: 8pt "Noto Sans CJK JP"; color: #666; } }')
    return document(title, page, f'<main class="doc {kind}">{body}</main>')


def character_sheets():
    template = (ROOT / "characters/sheet.html").read_text(encoding="utf-8")
    data = json.loads((ROOT / "characters/characters.json").read_text(encoding="utf-8"))
    characters = data["characters"]
    names = [("Strength", "力"), ("Dexterity", "{器用|きよう}さ"), ("Stamina", "体力"), ("Knowledge", "{知識|ちしき}"), ("Willpower", "{意志|いし}の力")]
    square = lambda on=False: f'<span class="sq{" on" if on else ""}"></span>'
    skill = lambda box, s: f'<div class="skill">{box}<div><b>{s[0]}</b> {s[1]}<p>{s[2]}<br>{s[3]}</p></div></div>'
    sheets = []
    for n, c in enumerate(characters, 1):
        values = {
            "n": n, "total": len(characters), "copyright": COPYRIGHT, "max_weight": c["max_weight"],
            "en": c["en"], "ja": c["ja"], "intro_en": c["intro_en"], "intro_ja": c["intro_ja"],
            "weapon_en": c["weapon"][0], "weapon_ja": c["weapon"][1],
            "weakness_en": c["weakness"][0], "weakness_ja": c["weakness"][1],
            "stats": "".join(f"<tr><td>{en} {ja}</td>{''.join(f'<td>{square(i < level)}</td>' for i in range(4))}</tr>"
                             for (en, ja), level in zip(names, c["stats"], strict=True)),
            "skills": "".join(skill("", s) for s in c["skills"]),
            "special": "".join(skill(square(), s) for s in c["special"]),
            "items": "".join(f"<tr><td>{square()}</td><td>{en} {ja}</td><td>{weight}</td></tr>"
                             for en, ja, weight in c["items"] + data["common_items"]),
        }
        sheets.append(furigana(re.sub(r"\{\{(\w+)\}\}", lambda m: str(values[m[1]]), template)))
    return document("Tomorrow's Heroes: Character Sheets", "@page { size: A4; margin: 0; }", "".join(sheets))


def document(title, page, body):
    css = (ROOT / "tools/style.css").read_text(encoding="utf-8")
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
            f'<meta name="author" content="Uberto Barbini"><style>{page}\n{css}</style></head><body>{body}</body></html>')


def chrome_path():
    chrome = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("Google Chrome not found: set CHROME to its path")
    return chrome


def write_pdf(content, target):
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp, "page.html")
        page.write_text(content, encoding="utf-8")
        pdf = Path(tmp, "out.pdf")
        subprocess.run([chrome_path(), "--headless", "--disable-gpu", f"--user-data-dir={tmp}/profile", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", page.as_uri()], check=True, capture_output=True, timeout=120)
        shutil.copyfile(pdf, ROOT / target)
    print("built", target)


if __name__ == "__main__":
    write_pdf(book("rules/rulebook.md", "Tomorrow's Heroes: Rulebook", "rulebook",
                   "TOMORROW'S HEROES / 明日のヒーローたち"), "rules/rulebook_en_ja.pdf")
    write_pdf(character_sheets(), "characters/character_sheets_en_ja.pdf")
    for folder, title in (("scenarios/01-dragon-nest-and-the-whispering-wood", "The Dragon Nest and the Whispering Wood"),
                          ("scenarios/02-the-false-prince", "The False Prince")):
        write_pdf(book(f"{folder}/gm_booklet.md", f"Tomorrow's Heroes: {title}", "adventure",
                       "TOMORROW'S HEROES / 明日のヒーローたち"), f"{folder}/gm_booklet_en_ja.pdf")
        if (ROOT / folder / "gm_maps.md").exists():
            write_pdf(book(f"{folder}/gm_maps.md", f"Tomorrow's Heroes: {title}, GM maps", "adventure",
                           "TOMORROW'S HEROES / 明日のヒーローたち"), f"{folder}/gm_maps_en_ja.pdf")
