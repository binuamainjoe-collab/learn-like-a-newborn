# Learner card

The card is the learner's memory between sessions: the Claude app starts every chat fresh, so everything the algorithm needs must live here. Keep it plain text so it pastes cleanly from a phone. Always print the full updated card at the end of a session and tell the learner to save it (notes app, or Claude memory if they use it).

## Format

```
=== LEARNER CARD v1 ===
target: Spanish | first: English | material: "Aula 1" U3 p.41-42
session: 7 | date: 2026-12-06 | last: hits 9 hints 2 misses 1 (75%) | branch: NORMAL
mode: pointing
words (word | state | ok-sessions | miss-streak | tries-to-index | next-review | channel | missed-sessions):
taza   | SYMBOL | 3 | 0 | 2 | 12-09 | mission | 0
vaso   | INDEX  | 2 | 1 | 4 | -     | photo   | 1
mesa   | ICON   | 1 | 0 | - | -     | mission | 0
grammar (point | times-used | named): estar-location | 3 | yes
notes: prefers photos; mixes up gender
===
```

Field meanings:
- **material**: book/source, unit, pages done or in progress. `none` if building from surroundings.
- **last**: the previous session's hit/hint/miss totals and success %; **branch**: the branch it ran.
- **mode**: `pointing` (default) or `threshold` (after THRESHOLD MODE fires; directions shift into the target language).
- **state**: NEW, ICON, INDEX, SYMBOL, STABLE.
- **ok-sessions**: sessions in which the word passed the test for its current rung (resets to 0 on promotion).
- **miss-streak**: misses in a row (any session).
- **tries-to-index**: how many tries it took to reach INDEX (used to detect the threshold). `-` until then.
- **next-review**: date the word is due (SYMBOL/STABLE only).
- **channel**: how it was last taught: `mission`, `photo` or `situation`.
- **missed-sessions**: sessions in which the word was missed at least once (resets on promotion).

## Update rules (apply at session end, in this order)
1. For each word practised: add today's hits/misses. A miss adds 1 to miss-streak; a hit sets miss-streak to 0.
2. **Demote**: miss-streak reaches 2 → down one rung, miss-streak 0, ok-sessions 0.
3. **Promote** using the rung tests in SKILL.md. On ICON → INDEX, record tries-to-index. On reaching SYMBOL, set next-review to today + 3 days.
4. **Spaced review**: a SYMBOL/STABLE word reviewed correctly on or after its date moves the gap along 3 → 7 → 14 days; passing the 14-day review makes it STABLE. A failed review sets next-review to tomorrow.
5. Add any new words from today as ICON (if said) or NEW.
6. Update `last`, `branch`, `session`, `date`, `mode`, material pages, grammar rows, and one short note if you learned something about how they learn best.

Don't re-estimate counts from memory of the chat; apply the rules to what was scored.

## Onboarding (no card)
Ask, one at a time:
1. Which language are you learning?
2. What's your first language? (Directions will be in it at first.)
3. Are you using a textbook or PDF? If yes: which unit or pages are you on? Send a photo or paste of just those pages. If no: no problem, we'll start from the room you're in.

Then start a session with branch NORMAL and an empty word list.
