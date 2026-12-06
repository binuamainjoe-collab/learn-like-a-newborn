"""Split The Symbolic Species PDF into one markdown file per TOC section.

Usage: python -I scripts/split_book.py <book.pdf> <out_dir>

Output goes to a gitignored corpus/ folder: the book text is copyrighted
and must never be committed.

Page markers like [p. 79] are the PRINTED book page numbers (from the
running heads), so graph facts can be cited against the paper book.
"""
import re
import sys
import textwrap
from pathlib import Path

import pymupdf

PARTS = {1: "part1-language", 2: "part2-brain", 3: "part3-coevolution"}
HEAD_RE = [
    re.compile(r"^(\d{1,3})\s*\S\s*(The Symbolic Species|Notes|Preface)$"),
    re.compile(r"^(?:Terrence W\. Deacon|Notes|Preface)\s*\S\s*(\d{1,3})$"),
]
HYPH = "-­�‐¬"
BOOK = "Book: The Symbolic Species (Terrence W. Deacon, 1997)."


def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:50].rstrip("-")


def join_lines(lines):
    out = ""
    for ln in lines:
        if not out:
            out = ln
        elif out[-1] in HYPH and ln[:1].islower():
            out = out[:-1] + ln
        else:
            out += " " + ln
    return out


def page_paras(doc, p):
    """Return (printed page number or None, list of paragraphs) for 1-based pdf page p."""
    printed = None
    paras = []
    for b in doc[p - 1].get_text("blocks"):
        if b[6] != 0:  # image block
            continue
        lines = []
        for ln in b[4].splitlines():
            s = ln.strip()
            if not s:
                continue
            m = next((r.match(s) for r in HEAD_RE if r.match(s)), None)
            if m:
                printed = int(m.group(1))
                continue
            if re.fullmatch(r"\d{1,3}", s):
                continue
            if s.startswith("C H A P T E R"):  # endnotes chapter divider
                s = "### CHAPTER " + s[len("C H A P T E R"):].replace(" ", "")
            lines.append(s)
        if not lines:
            continue
        # spaced-out vertical "C H A P T E R O N E" on chapter openers
        if all(len(x) <= 2 for x in lines) and len(lines) > 3:
            continue
        text = join_lines(lines)
        # drop cap: single letter block followed by its word's rest
        if paras and len(paras[-1]) == 1 and paras[-1].isupper() and text[:1].islower():
            paras[-1] = paras[-1] + text
        else:
            paras.append(text)
    return printed, paras


def norm(s):
    return re.sub(r"[^a-z]", "", s.lower())


def find_title(paras, title):
    t = norm(title)[:25]
    for i, para in enumerate(paras):
        if norm(para).startswith(t):
            return i
    return None


def assemble(doc, start, end, title=None, next_title=None, next_on_end=False):
    body = []  # paragraphs
    for p in range(start, end + 1):
        printed, paras = page_paras(doc, p)
        if title and p == start:
            k = find_title(paras, title)
            if k is not None:
                paras = paras[k:]
        if next_title and next_on_end and p == end:
            k = find_title(paras, next_title)
            if k is not None:
                paras = paras[:k]
        marker = f"[p. {printed}]" if printed else f"[pdf p. {p}]"
        if not paras:
            continue
        first = paras[0]
        if body and first[:1].islower():
            prev = body[-1]
            if prev[-1] in HYPH:
                word, _, rest = first.partition(" ")
                body[-1] = prev[:-1] + word + f" {marker} " + rest
            else:
                body[-1] = prev + f" {marker} " + first
            paras = paras[1:]
        else:
            body.append(marker)
        body.extend(paras)
    body = [b.replace("�", "o") for b in body]
    return "\n\n".join(textwrap.fill(b, 100) for b in body)


def main(pdf, out_dir):
    doc = pymupdf.open(pdf)
    out_dir = Path(out_dir)

    entries = []  # (kind, meta, start_page)
    part, chapter, sec_idx = 0, None, 0
    for lvl, title, page in doc.get_toc():
        if title == "Preface":
            entries.append(("preface", {"title": "Preface"}, page))
        elif title.startswith("PART "):
            part += 1
            entries.append(("break", None, page))
        elif title == "Notes":
            entries.append(("break", None, page))
            break
        elif lvl == 2 and re.match(r"\d+\.", title):
            num = int(title.split(".")[0])
            chapter = (num, title.split(".", 1)[1].strip())
            sec_idx = 0
            entries.append(("break", None, page))
        elif lvl == 3 and chapter:
            sec_idx += 1
            entries.append(("section", {"part": part, "chapter": chapter,
                                        "idx": sec_idx, "title": title}, page))

    written = []
    for i, (kind, meta, start) in enumerate(entries):
        if kind == "break":
            continue
        nxt_kind, nxt_meta, nxt = entries[i + 1]
        if nxt_kind == "break":  # chapters/parts start on a fresh page
            end, next_title, on_end = nxt - 1, None, False
        else:  # next section may start mid-page: share that page, cut at heading
            end, next_title, on_end = nxt, nxt_meta["title"], True
        end = max(end, start)
        if kind == "preface":
            body = assemble(doc, start, end)
            path = out_dir / "00-preface.md"
            header = f"# Preface\n\n{BOOK} PDF pages {start}-{end}.\n\n"
        else:
            num, ctitle = meta["chapter"]
            body = assemble(doc, start, end, meta["title"], next_title, on_end)
            path = (out_dir / PARTS[meta["part"]] / f"ch{num:02d}-{slug(ctitle)}"
                    / f"{num:02d}-{meta['idx']}-{slug(meta['title'])}.md")
            header = (f"# {num}.{meta['idx']} {meta['title']}\n\n{BOOK} Part {meta['part']}, "
                      f"Chapter {num} \"{ctitle}\", section {meta['idx']}.\n\n")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(header + body + "\n", encoding="utf-8")
        written.append(path)

    # Endnotes, one file per part (pdf page ranges from the Notes TOC entries)
    for p_no, (a, b) in {1: (467, 471), 2: (472, 481), 3: (482, 486)}.items():
        path = out_dir / "notes" / f"notes-{PARTS[p_no]}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# Endnotes for {PARTS[p_no]}\n\n{BOOK} Notes are numbered per "
                        f"chapter; a '### CHAPTER' line starts each chapter's notes (its number may be "
                        f"missing from the PDF text, so count the dividers in order).\n\n"
                        + assemble(doc, a, b) + "\n", encoding="utf-8")
        written.append(path)

    total = 0
    for w in written:
        n = len(w.read_text(encoding="utf-8").split())
        total += n
        print(f"{n:6d} words  {w.relative_to(out_dir)}")
    print(f"{len(written)} files, {total} words")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
