# Design + Plan: "Learn Like a Newborn" language skill (built on *The Symbolic Species* graph)

## Context
Step 2 of the project. Step 1 (done, commit `640f986`) built a graphify knowledge graph of Deacon's *The Symbolic Species*: 1,445 concepts, 215 tagged with `learning_relevance`, all with `description` + page (`source_location`).

**The problem (user's words, paraphrased):** people study languages like math or physics — memorizing rules — and it doesn't stick. People who really learn do it through live interaction with people and the world. Less social people need another way in: **interacting with their surroundings.**

**The skill's job:** help the user (1) **understand symbolism** (Deacon's ladder: icon → index → symbol) and (2) **learn a new language the way a newborn does**, using that ladder — while working from the textbook/PDF they already use.

## Goals
- Turn the learner's own material (textbook/PDF unit) into real-world experiences: missions in their surroundings + optional photos.
- Every word climbs the ladder: **heard/sound (icon) → tied to a real thing in their world (index) → used in relation to other words (symbol)**.
- Learner understands *why* it works through tiny "name what just happened" moments.
- Cheap: ~3–5k tokens of skill overhead per normal session.

## Non-goals
- Not a textbook replacement, not a grammar course, not a translation dictionary.
- No speech recognition / audio grading (Claude app text + photos only).
- No shipping the book text (copyrighted) or the full 2.2 MB graph.

## Anti-goals (failure even if it "works")
- Feels like studying math: rule tables first, drills, word lists with translations.
- Target words translated into the learner's language (word→word instead of word→world).
- Theory lectures about Deacon instead of experiences.
- Reading a whole PDF every session (expensive).

## Decisions made with the user
| Question | Decision |
|---|---|
| How Claude touches surroundings | **Missions (core) + photos (boost)** |
| Learner's first language | **Directions only; target words never translated.** Meaning always comes from pointing (photo/mission). Directions drift into target language over time. |
| Where it runs | **Claude app (claude.ai, phone/web)**. Progress lives in a **learner card** Claude writes at session end; user pastes it next time (or uses Claude memory). Card format kept portable so a Claude Code file-save version is easy later. |
| Learner's material | **Textbook/PDF supplies *what*, ladder supplies *how*.** Claude reads only the unit/pages the learner names. Works without material too (builds from surroundings). |
| Grammar | **Use first, name later**: grammar point → linking game in real situations → then "here's the textbook's name for what you've been doing." |
| Knowledge-graph use | **Playbook + small concept library** (approach B below). |
| Words you can't point at (verbs, "but", feelings) | **Situations**: act out, mini-scene, contrast with known words, or describe a *situation* in the first language — never the word's translation. |
| Languages | **Any language.** Non-Latin scripts: sound first (romanization / phone read-aloud), writing system later as its own ladder. |

### Builder-check answers (my calls, correctable)
- **How material arrives:** onboarding asks for a **photo or paste of just the current page(s)**; the card stores unit + page. If a learner attaches a whole PDF, Claude works only from the named pages after that. The 3–5k token goal covers *skill files only*; the learner's own pages are extra and outside the skill's control.
- **Rung 1 "heard" without audio:** sound comes from the textbook's audio, the phone's read-aloud, or a simple respelling Claude gives (e.g. *TAH-sah*). Missions say "say it out loud."
- **Concept library size:** include **all 215 tagged concepts + core concepts (~250 entries)**, each short (~80 tokens: label, 1–2 line description, learning note, page, related). 6–8 topic files, each ≤ ~5k tokens. No 150 cap.

## Approaches considered (graph use)
- **A. Playbook only** — cheapest; can't answer deep "why?" questions.
- **B. Playbook + ~250-concept library in small topic files (CHOSEN)** — same everyday cost; topic file (~3–5k tokens) opened only on a "why?" or to justify a choice.
- **C. Full graph + search script** — needs code execution enabled in the user's Claude app; heavy for little teaching gain.

## Skill design

### The algorithm (rules in text — user chose B; a `planner.py` version can come later)
Claude applies these rules itself from the numbers on the learner card. To keep it close to deterministic:
- The card stores **explicit counters** per word, not impressions.
- Branches are checked **in a fixed order; first match wins**.
- Claude prints one **plan line** at session start showing the branch and why (e.g. `Branch: STEP BACK — last success 52% < 60%`), so the choice can be checked.
- Counters are updated by fixed rules at session end, never re-estimated.

**Word states** (per word): `NEW → ICON → INDEX → SYMBOL → STABLE`
| Move | Test |
|---|---|
| NEW → ICON | learner says/repeats it after hearing it once in a mission |
| ICON → INDEX | picks the right real thing (mission/photo) correctly in **2 separate sessions** |
| INDEX → SYMBOL | uses it correctly with **≥2 other words**, **2 times** |
| SYMBOL → STABLE | still correct after spaced gaps of **3, 7, 14 days** |
| Any → one rung down | **2 misses** in a row |

**Outer loop — session branch** (check in this order):
1. **REVIEW FIRST** — ≥8 words due for spaced review → mostly review, ≤2 new words.
2. **STEP BACK** — last session success < 60% → 2 new words, more photos/pointing, simpler missions.
3. **CHANGE CHANNEL** — any word missed in 3 sessions → re-teach it via a different channel (photo ↔ mission ↔ situation).
4. **THRESHOLD MODE** — success > 85% **and** acceleration (avg tries to reach INDEX for the last 5 words < avg for the 5 before) → linking games first, unit grammar (use first, name after), directions shift into target language. (This is how the skill detects Deacon's symbolic threshold.)
5. **ADVANCE** — ≥80% of current unit's words at SYMBOL+ → move to next pages of the material.
6. **NORMAL** — otherwise: 3–5 unit words, one mission + one linking game.

**Inner loop — per item:** present → learner tries → score `hit / hint / miss` → miss: switch to an easier channel for that word; 3 hits in a row: make the next item harder (more words linked, less first-language direction).

**Success %** = hits / (hits + hints + misses) for the session.
1. **Start**: read pasted learner card (or run a 3-question onboarding: target language, first language, material + where they are).
2. **Read only the named unit/pages** of their material; pull its words, dialogue, grammar point.
3. **Pick focus** from card: words to move up one rung.
4. **Mission** in their surroundings (touch/point/say; output-light for new words). Photo invited when it helps.
5. **Linking game**: put words in relation (*la taza está en la mesa* → move it, tell me where) — the push toward symbol.
6. **Grammar** (if the unit has one): use it in the game first, then name it with the textbook's term.
7. **Symbolism moment**: 1–3 sentences naming the rung they just climbed.
8. **End**: write updated learner card. Session ≈ 10–15 min.

### Hard rules (in SKILL.md)
- Never translate target words. First language only for directions/explanations.
- Meaning comes from the world (mission/photo), never from another word list.
- Rule shown only after use. No rule tables up front.
- Read only the pages named; never the whole PDF.
- Theory only as short "name it" moments, or when asked.
- Load a concept file only when the learner asks *why* or a teaching choice needs backing.

### Learner card (portable text block)
```
=== LEARNER CARD v1 ===
target: Spanish | first: English | material: "Aula 1" U3 p.41-42
session: 7 | date: 2026-12-06 | last: hits 9 hints 2 misses 1 (75%) | branch: NORMAL
mode: pointing            # pointing | threshold
words (word | state | ok-sessions | miss-streak | tries-to-index | next-review | channel):
taza   | SYMBOL | 3 | 0 | 2 | 12-09 | mission
vaso   | INDEX  | 2 | 1 | 4 | -     | photo
mesa   | ICON   | 1 | 0 | - | -     | mission
grammar (point | used | named): estar-location | 3 | yes
notes: prefers photos; mixes up gender
===
```
Card stays plain text so it pastes cleanly on a phone and a later `planner.py` can parse it.

### File layout (Claude app skill, uploaded as zip)
```
skill/learn-like-a-newborn/
  SKILL.md                     # ~2k tokens: trigger description, loop, hard rules, file map
  reference/
    ladder-playbook.md         # ladder method, ~15 principles from the book w/ page refs,
                               # signs of the symbolic threshold, how words change rung
    missions.md                # mission + photo recipes per rung; textbook unit → missions/scenes;
                               # use-first-name-later grammar recipe
    symbolism-moments.md       # short plain explanations to name each rung/experience
    learner-card.md            # card format + update rules + onboarding questions
  concepts/                    # generated from graph.json, ~250 concepts, each ≤5k tokens
    children-and-learning.md   # less is more, critical period, languages adapt to children…
    symbols-and-reference.md   # icon/index/symbol, hierarchy, threshold, Sherman & Austin…
    grammar-and-syntax.md      # UG critique, combinatorial rules, use-first…
    brain-and-language.md      # prefrontal, lateralization, aphasia (light)
    social-and-ritual.md       # ritual, repetition, symbols are social…
    mind-and-self.md           # consciousness, symbolic self, empathy/narrative
```

## Tracking
GitHub repo `learn-like-a-newborn` (private), Project board "Learn Like a Newborn", issues #1-#8 = build steps 1-7 plus simulated tests.

## Build steps
1. **Write design doc** to `C:\Users\ijo83\symbolic-species-kg\docs\2026-12-06-learn-like-a-newborn-design.md` (this content) and commit.
2. **Concept library generator** `scripts/build_concepts.py`: from `graphify-out/graph.json` select all 215 `learning_relevance` nodes + canonical core concepts (symbolic_reference, symbolic_threshold, hierarchy_of_reference, less_is_more_hypothesis, languages_adapt_to_children, baldwinian_evolution, …); group into 6–8 topic files by community; each entry ≈80 tokens = label, 1–2 line description, learning note, page, 3 related concepts. Enforce ≤ ~5k tokens per file (split a file if over).
3. **Fix page refs for core concepts**: graph sometimes stores a non-primary page (e.g. Symbolic Threshold shows p. 44; main section starts p. 79). For every concept cited in the playbook, verify the page by searching `corpus/` and correct it.
4. **Author** SKILL.md + 4 reference files by hand from the graph (paraphrase only; cite pages).
5. **Copyright check** script: no 12+ word overlap between any skill file and `corpus/`.
6. **Token budget check**: SKILL.md ≤ ~2.5k tokens; each reference/concept file ≤ ~5k.
7. **Package** `dist/learn-like-a-newborn.zip` for Claude app upload.
8. **Commit + push** after each issue; close it with `Closes #N`.

## Verification
- Budget + copyright scripts pass.
- **Simulated sessions**: a subagent role-plays the learner against the skill in 5 scenarios — (a) new Spanish learner with a pasted textbook page, (b) no material, (c) returning with a learner card, (d) asks a deep "why does this work?", (e) Japanese learner with an abstract word ("to think"). Plus (f) **branch tests**: feed hand-made cards that should trigger each of the 6 branches and check the printed plan line picks the right one and the updated counters follow the rules. Check: no target-word translation (situations used for abstract words); mission uses surroundings; grammar named only after use; works from the given page only; card produced; concept file loaded only in (d); sound-first handling in (e).
- **Real test by user**: upload zip in the Claude app, run one phone session with a photo and a mission.

## Left to the builder (my calls, correctable)
- Skill name `learn-like-a-newborn`; lives in the same repo under `skill/`.
- Exact topic split of the concept files.
- Wording of missions and symbolism moments.
