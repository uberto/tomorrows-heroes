# Tomorrow's Heroes / 明日のヒーローたち

A tabletop role-playing game made specifically for kids, in English and Japanese.
子どものために作った、かんたんなファンタジー TRPG です（英語・日本語）。

Six beginner adventurers set out to become heroes. They will make mistakes, get into trouble, and sometimes
succeed by accident. The fun is seeing what happens when they work together.

## Who is it for? / だれのためのゲーム？

- **Kids**, first of all: also those who have never played a role-playing game.
- **Parents, teachers and friends** who want to tell a story together with them, even as first-time Game Masters.
- **Adults who don't particularly enjoy stats tables and complicated rules.** We understand the challenge those games offer;
  this one is just after a different kind of fun.

子どもたちと、いっしょに物語を楽しみたい大人のためのゲームです。むずかしいルールや数字の表が苦手な大人にもおすすめです。

What to expect:

- **Minimal setup.** Print the sheets, grab some dice and pencils, pick an adventurer and start.
- **No way to lose.** A bad roll never ends the adventure: it gives the story a new turn, and the adventurers can try another way.
- **Better together.** The adventurers get through by helping each other and combining their ideas.
- **Enjoying it is the point.** There is no single right solution, and imagination counts more than rules.

## What to print

| File | For | Pages |
|---|---|---|
| [Rulebook](rules/rulebook_en_ja.pdf) | Everyone | 9, A4 |
| [Character sheets](characters/character_sheets_en_ja.pdf) | One page per player | 6, A4 |
| [Adventure 1: The Dragon Nest and the Whispering Wood](scenarios/01-dragon-nest-and-the-whispering-wood/gm_booklet_en_ja.pdf) | **Game Master only: spoilers!** | 12, A4 |
| [Adventure 2: The False Prince](scenarios/02-the-false-prince/gm_booklet_en_ja.pdf) | **Game Master only: spoilers!** | 12, A4 |
| [Adventure 2: GM maps](scenarios/02-the-false-prince/gm_maps_en_ja.pdf) | **Game Master only: spoilers!** | 5, A4 |

[Adventure 1 player cards / 冒険1のプレイヤー用カード](scenarios/01-dragon-nest-and-the-whispering-wood/player_cards.md) — The GM can show one bilingual card at a time or print the nine-page set.
GMは日英併記のカードを1枚ずつ見せたり、9枚まとめて印刷したりできます。

[Adventure 2 player cards / 冒険2のプレイヤー用カード](scenarios/02-the-false-prince/player_cards_en_ja.pdf) — Nine bilingual text cards; the pictures are still to come. Card 9 is optional.
絵はこれから作ります。9枚目は省略できます。

You also need pencils and dice: D4, D6, D8, D10, D12 and D20.

## How to play, in short

1. The Game Master (GM) describes the situation, and a player says what their character tries to do.
2. If it is a basic thing the character is naturally good at, it just works: a troll needs no die to move a boulder, a human does.
   Otherwise, if the outcome is uncertain and interesting, the GM picks a stat.
3. Roll the die for that stat's level: 1 = D4, 2 = D6, 3 = D8, 4 = D10.
   Skills never change the die, but a fitting skill makes the outcome better. Each adventurer can also choose one special skill, such as invisibility: using it rolls a D12.
4. Read the result. The GM decides what actually happens, considering what is possible:

| Roll | Result |
|---|---|
| 6 or more | Full success |
| 4–5 | Partial success: it works, but with a cost or complication |
| 1–3 | Failure: something goes wrong and the situation changes |

Two partial successes by different players on the same problem make a full success.

Fights use the same rolls. One success beats a small enemy; a big one takes teamwork, and the GM decides when it has had enough. Enemies never roll, and nobody dies.

Playing the same character in a new adventure? Improve one stat by one level (up to 4), but keep the same special skill. You keep your rewards, and stress goes back to 0.

After a bad roll, a player can take stress to improve the result by one step. Too much stress means Burnout: the adventurer
skips some turns and the others must protect them. The rulebook also covers luck rolls and flashbacks.

## The adventurers

| Character | Skills | Weakness |
|---|---|---|
| Thief / 盗賊 | Sneaking, Climbing, Bargaining | Greedy |
| Hero / 勇者 | Sword Fighting, Speed, Horse Riding | Reckless and proud |
| Dwarf / ドワーフ | Mining, Stonecraft, Woodcutting | Slow |
| Forest Elf / 森のエルフ | Archery, Plant Lore, Rope Walking | Physically weak |
| Rock Troll / 岩トロール | Crushing, Carrying, Illusion Sense | Stupid |
| Wizard / 魔法使い | Magic, Ancient History, Magic Sense | Cowardly |

## Changing the game

Edit the text, never the PDFs; then run `python3 tools/build.py` to make the PDFs again.
It needs Python 3, Google Chrome and the Noto Serif and Noto Sans CJK JP fonts, nothing else.

| To change | Edit |
|---|---|
| The rules | [rules/rulebook.md](rules/rulebook.md) |
| A character's stats, skills, items or texts | [characters/characters.json](characters/characters.json) |
| The layout of the character sheet | [characters/sheet.html](characters/sheet.html) |
| Adventure 1 (**spoilers!**) | [gm_booklet.md](scenarios/01-dragon-nest-and-the-whispering-wood/gm_booklet.md) |
| Adventure 1 player cards | [illustration_prompts.md](scenarios/01-dragon-nest-and-the-whispering-wood/illustration_prompts.md), then run `python3 tools/build_cards.py` |
| Adventure 2 (**spoilers!**) | [gm_booklet.md](scenarios/02-the-false-prince/gm_booklet.md) |
| Adventure 2 maps (**spoilers!**) | [gm_maps.md](scenarios/02-the-false-prince/gm_maps.md): each letter or symbol in a `map` block is one square |
| Adventure 2 player cards | [illustration_prompts.md](scenarios/02-the-false-prince/illustration_prompts.md), then run `python3 tools/build_cards.py 2` |
| Fonts, colours, spacing | [tools/style.css](tools/style.css) |

The rulebook also lists the characters, so a change to a character goes in both places.

A scenario holds only the story: the rules stay in the rulebook, and scenarios refer to it.
To add one, put its text in a new numbered folder such as `scenarios/03-short-name/`, add it at the end of
`tools/build.py` and to the table above.

## Licence

© 2026 Uberto Barbini. Everything here is under the
[Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/):
you may copy, share, translate, change and even sell it, as long as you give credit, link to the licence and say what you changed.
Full text in [LICENSE](LICENSE).

Suggested credit: "Tomorrow's Heroes" by Uberto Barbini, CC BY 4.0.
