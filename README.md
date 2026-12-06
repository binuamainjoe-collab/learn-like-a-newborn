# Learn Like a Newborn

A Claude skill that teaches any language the way a baby learns one, built on Terrence Deacon's
*The Symbolic Species* (1997): every word climbs **icon → index → symbol**. Your textbook decides
*what* you learn; your surroundings (missions and photos) decide *how*. No word lists with
translations, grammar named only after you've used it.

## Install (Claude app)
1. Download `dist/learn-like-a-newborn.zip`.
2. In Claude: **Settings → Capabilities → Skills → Upload skill**, pick the zip.
3. Make sure the skill is switched on.

## Use
- Start a chat: *"I'm learning Spanish, I speak English. Here's today's page"* + a photo of the page.
  No book? *"I want to learn Italian, I'm in my kitchen."*
- Do the missions (touch, point, say it out loud; send a photo when asked).
- At the end Claude prints a **LEARNER CARD**. Save it (notes app) and paste it at the start of
  your next session: that's how Claude remembers your progress.

## What's in this repo
| Path | What |
|---|---|
| `skill/learn-like-a-newborn/` | The skill: `SKILL.md`, `references/`, `concepts/` |
| `graphify-out/` | Knowledge graph of the book (`graph.html`, `GRAPH_REPORT.md`, `wiki/`) |
| `docs/` | Design doc |
| `scripts/` | Book splitter, concept-library builder, checks, packager |

The book text itself is copyrighted and is **not** in this repo (`corpus/` is gitignored).
Everything in the skill is paraphrase with page references.

## License
MIT (see `LICENSE`) for the skill, scripts and graph in this repo. It doesn't cover *The Symbolic
Species* itself: the ideas are Deacon's, and the book is © its author and publisher.

## Rebuild
```
python -I scripts/build_concepts.py   # concepts/ from graph.json
python -I scripts/check_skill.py      # copyright overlap + token budget
python -I scripts/package_skill.py    # checks, then dist/learn-like-a-newborn.zip
```
`check_skill.py` needs `corpus/` locally (run `scripts/split_book.py` on your own copy of the book).
