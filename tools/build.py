#!/usr/bin/env python3
"""Build the PDFs from the text sources: python3 tools/build.py

Needs only Python 3, Google Chrome (or set CHROME) and the Noto Sans CJK JP and Noto Serif fonts.
Handles just the Markdown these books use: headings, paragraphs, lists, tables, > boxes, **bold**, <br>.
"""
import html
import json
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
            "n": n, "total": len(characters), "copyright": COPYRIGHT,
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


def write_pdf(content, target):
    chrome = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("Google Chrome not found: set CHROME to its path")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp, "page.html")
        page.write_text(content, encoding="utf-8")
        pdf = Path(tmp, "out.pdf")
        subprocess.run([chrome, "--headless", "--disable-gpu", f"--user-data-dir={tmp}/profile", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", page.as_uri()], check=True, capture_output=True, timeout=120)
        shutil.copyfile(pdf, ROOT / target)
    print("built", target)


if __name__ == "__main__":
    write_pdf(book("rules/rulebook.md", "Tomorrow's Heroes: Rulebook", "rulebook",
                   "TOMORROW'S HEROES / 明日のヒーローたち"), "rules/rulebook_en_ja.pdf")
    write_pdf(character_sheets(), "characters/character_sheets_en_ja.pdf")
    folder = "scenarios/01-dragon-nest-and-the-whispering-wood"
    write_pdf(book(f"{folder}/gm_booklet.md", "Tomorrow's Heroes: The Dragon Nest and the Whispering Wood", "adventure",
                   "TOMORROW'S HEROES / 明日のヒーローたち"), f"{folder}/gm_booklet_en_ja.pdf")
