"""Build the skill's concept library from the knowledge graph.

Usage: python -I scripts/build_concepts.py
Reads graphify-out/graph.json, writes skill/learn-like-a-newborn/concepts/*.md

Selects every node with a `learning_relevance` note plus a fixed set of core
concepts, groups them into topic files by graph community, and keeps each
file under a token budget (~4 chars per token).
"""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPH = ROOT / "graphify-out" / "graph.json"
OUT = ROOT / "skill" / "learn-like-a-newborn" / "concepts"
MAX_TOKENS = 5000

CORE = [
    "symbolic_reference", "indexical_reference", "iconic_reference", "icon", "index", "symbol",
    "hierarchy_of_reference", "symbolic_threshold", "symbol_learning", "combinatorial_rules",
    "less_is_more_hypothesis", "languages_adapt_to_children", "children_language_learning",
    "critical_period", "baldwinian_evolution", "language_as_parasite", "universal_grammar",
    "sherman_and_austin", "kanzi", "ritual", "prefrontal_expansion", "language_coevolution",
]

# The graph keeps the page of whichever chunk described a concept first, which is
# often an early preview. These are the pages of each core idea's main discussion
# (printed book pages), checked against the section text and term frequency.
PAGE_OVERRIDES = {
    "symbolic_reference": "p. 79", "indexical_reference": "p. 73", "iconic_reference": "p. 73",
    "hierarchy_of_reference": "p. 69", "symbolic_threshold": "p. 79", "sherman_and_austin": "p. 84",
    "kanzi": "p. 125", "less_is_more_hypothesis": "p. 128", "languages_adapt_to_children": "p. 109",
    "critical_period": "p. 122", "baldwinian_evolution": "p. 322", "language_as_parasite": "p. 111",
    "combinatorial_rules": "p. 99", "ritual": "p. 401", "universal_grammar": "p. 102",
    "prefrontal_expansion": "p. 257", "children_language_learning": "p. 122",
    "mnemonic_overload": "p. 89", "symbol_learning": "p. 92",
}

TOPICS = {
    "symbols-and-reference": ("Symbols and reference",
        "Icon, index, symbol; how words get meaning; the symbolic threshold.",
        ["Peirce", "Hierarchy of Reference", "Symbolic Reference", "Reference Problem",
         "Symbolic Threshold", "Indexical Reference", "Words as Web", "Word Association",
         "Williams Syndrome", "Convergence Zones"]),
    "children-and-learning": ("Children and learning",
        "Why children learn languages so well, and what that means for any learner.",
        ["Children Learn Better", "Languages Adapt to Children", "Creoles", "Critical Period",
         "Fail-Safe", "Chomsky's Handstand", "Autism"]),
    "grammar-and-patterns": ("Grammar and patterns",
        "How grammar emerges from symbol use, and Deacon's critique of innate grammar.",
        ["Symbolic Insight", "Universal Grammar", "Agrammatism", "Language Universals",
         "Missing Simple Languages"]),
    "speech-and-sound": ("Speech and sound",
        "Voice, prosody, calls versus words, and how speech evolved.",
        ["Speech Evolution", "Vocal Learning", "Brainstem Vocal", "Lateralization & Prosody",
         "Prosody, Humor", "Cortical Takeover", "Laughter", "Hominid Fossils", "Innate Calls"]),
    "brain-and-language": ("Brain and language",
        "Where language lives in the brain (and where it does not).",
        ["Prefrontal", "Localizing", "Imaging", "PET", "Darwinian Brain", "Brain Size",
         "Genes", "Phrenology", "Bates", "Distributed Symbols", "Displacement", "Broca",
         "Wernicke", "Transplant", "Dorsolateral", "Handedness", "Notes: Part Two"]),
    "evolution-and-society": ("Evolution and society",
        "How language and brains co-evolved, and the social origins of symbols.",
        ["Baldwinian", "Human Paradox", "Parasite", "Ritual", "Social Contract", "Prehistory",
         "Homo symbolicus", "Marriage", "Hunting", "Social Carnivores", "Stone Tools",
         "Notes: Part One", "Notes: Part Three"]),
    "mind-and-self": ("Mind and self",
        "Consciousness, the symbolic self, empathy and what symbols do to a mind.",
        ["Symbolic Self", "Empathy", "Machine Minds", "Consciousness", "Ethics", "Savants"]),
}
FALLBACK = "evolution-and-society"


def topic_for(community_name):
    for key, (_, _, needles) in TOPICS.items():
        if any(n.lower() in (community_name or "").lower() for n in needles):
            return key
    return FALLBACK


def page_num(loc):
    m = re.search(r"(\d+)", loc or "")
    return int(m.group(1)) if m else 10**6


def main():
    g = json.loads(GRAPH.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in g["nodes"]}
    degree = defaultdict(int)
    neigh = defaultdict(set)
    for e in g["links"]:
        s, t = e["source"], e["target"]
        degree[s] += 1
        degree[t] += 1
        neigh[s].add(t)
        neigh[t].add(s)

    chosen = {nid for nid, n in nodes.items() if n.get("learning_relevance")}
    chosen |= {c for c in CORE if c in nodes}
    missing = [c for c in CORE if c not in nodes]
    if missing:
        print("core ids not in graph:", missing)

    groups = defaultdict(list)
    for nid in chosen:
        groups[topic_for(nodes[nid].get("community_name"))].append(nid)

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.md"):
        old.unlink()

    total = 0
    for key, ids in groups.items():
        title, blurb, _ = TOPICS[key]
        ids.sort(key=lambda i: (-degree[i], nodes[i]["label"]))
        entries = []
        for nid in ids:
            n = nodes[nid]
            rel = sorted((x for x in neigh[nid] if x in nodes and nodes[x].get("file_type") != "document"),
                         key=lambda x: -degree[x])[:3]
            page = PAGE_OVERRIDES.get(nid) or n.get("source_location") or "p. ?"
            parts = [f"### {n['label']} ({page})",
                     (n.get("description") or "").strip()]
            if n.get("learning_relevance"):
                parts.append(f"*For learners:* {n['learning_relevance'].strip()}")
            if rel:
                parts.append("Related: " + ", ".join(nodes[x]["label"] for x in rel))
            entries.append("\n".join(parts))

        # split into parts that each stay under the token budget
        head = f"# {title}\n\n{blurb} Page numbers refer to the printed book.\n\n"
        est = len(head + "\n\n".join(entries)) / 4
        nparts = int(est // MAX_TOKENS) + 1
        size = -(-len(entries) // nparts)  # even split, ceil
        files = [entries[i:i + size] for i in range(0, len(entries), size)]
        for i, part in enumerate(files, 1):
            name = f"{key}.md" if len(files) == 1 else f"{key}-{i}.md"
            text = head + "\n\n".join(part) + "\n"
            (OUT / name).write_text(text, encoding="utf-8")
            total += len(part)
            print(f"{name:32s} {len(part):3d} concepts  ~{len(text)//4:5d} tokens")
    print(f"total {total} concepts")


if __name__ == "__main__":
    main()
