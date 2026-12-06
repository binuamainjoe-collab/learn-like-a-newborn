"""Check the skill before shipping.

Usage: python -I scripts/check_skill.py
1. Copyright: no skill file may share a run of 12+ words with the book text in corpus/.
2. Budget: SKILL.md <= 2500 tokens, every other file <= 5000 tokens (~4 chars per token).
Exits 1 on any failure.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "learn-like-a-newborn"
CORPUS = ROOT / "corpus"
N = 12
BUDGET = {"SKILL.md": 2500}
DEFAULT_BUDGET = 5000


def words(text):
    return re.findall(r"[a-z0-9']+", text.lower())


def shingles(ws):
    return {" ".join(ws[i:i + N]) for i in range(len(ws) - N + 1)}


def main():
    failed = False
    files = sorted(SKILL.rglob("*.md"))

    if not CORPUS.exists():
        print("corpus/ missing: copyright check skipped (run scripts/split_book.py first)")
        failed = True
    else:
        book = set()
        for f in CORPUS.rglob("*.md"):
            book |= shingles(words(f.read_text(encoding="utf-8")))
        for f in files:
            hits = shingles(words(f.read_text(encoding="utf-8"))) & book
            if hits:
                failed = True
                print(f"COPY  {f.relative_to(SKILL)}: {len(hits)} shared {N}-word runs, e.g. '{next(iter(hits))}'")
        print(f"copyright: checked {len(files)} files against {len(book):,} book runs")

    total = 0
    for f in files:
        tok = len(f.read_text(encoding="utf-8")) // 4
        total += tok
        limit = BUDGET.get(f.name, DEFAULT_BUDGET)
        flag = "OVER" if tok > limit else "ok  "
        failed |= tok > limit
        print(f"{flag}  ~{tok:5d} / {limit} tokens  {f.relative_to(SKILL)}")
    print(f"total ~{total:,} tokens across {len(files)} files")
    print("FAILED" if failed else "ALL CHECKS PASSED")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
