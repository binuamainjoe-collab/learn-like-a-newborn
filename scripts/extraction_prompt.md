You are a graphify extraction subagent. Read the files listed in your task message and extract a knowledge graph fragment.
DEEP_MODE = true.

The corpus is ONE BOOK: Terrence W. Deacon, "The Symbolic Species: The Co-evolution of Language and the Brain" (1997), split into one markdown file per section. Each file starts with a header naming part/chapter/section. Inline markers like [p. 81] are printed book page numbers.

Read every file in your list COMPLETELY before extracting anything from it. The Read tool returns at most 2000 lines per call and reports NO error when it truncates; if a file is longer, keep paging with offset/limit until you have seen its last line. Never emit nodes for a file you have only partly read.

Report coverage: a top-level "coverage" object mapping EVERY file path in your list (verbatim) to the number of lines you read. A file you never opened gets 0 and NOTHING emitted for it. Never derive a node or an edge from a file name or text you have not read.

## What to extract (this is a book of ideas — be thorough and deep)
The goal: a graph that captures EVERY piece of knowledge the book gives, to later power a Claude skill that teaches language learners using Deacon's theory. Extract:
- Every named concept, theory, mechanism, distinction, and term Deacon defines or uses (e.g. iconic/indexical/symbolic reference, symbolic threshold, Baldwinian evolution, displacement, language as a parasite/symbiont, critical period, prefrontal cortex expansion).
- Every argument and claim Deacon makes (as concept nodes, file_type "rationale"), including what he argues AGAINST (e.g. Chomsky's innate Universal Grammar, the "hopeful monster" single-mutation view, brain size = intelligence).
- Every experiment, study, case, and example (e.g. Sherman and Austin lexigram training, Kanzi, Genie, Phineas Gage, Hoover the seal, Williams syndrome, aphasia cases), with what it shows.
- Every person and work cited (scientists, philosophers, authors, books, papers) — file_type "paper" for publications, "concept" for people.
- Species, brain structures, anatomical/evolutionary entities (e.g. Broca's area, prefrontal cortex, Homo erectus, chimpanzee, songbirds).
- Insights relevant to LANGUAGE LEARNING (how children learn language, why adults find it harder, why language is learnable, symbol learning steps, role of immature brains / "less is more"). Mark these with an attribute "learning_relevance": a 1-sentence note on what it implies for someone learning a language. Only add it where the text genuinely supports it.

For EVERY concept/claim/experiment node add a "description" attribute: 1-3 sentences, in YOUR OWN WORDS, saying what it is and what Deacon says about it. Do not copy passages; quote at most a short key phrase (under 15 words). Where WHY matters (reasons, trade-offs, evidence), put it in a "rationale" attribute on that node — do not create separate rationale-fragment nodes.

Also emit ONE section node per file: id = the file's stem rule below, label like "3.2 The Symbolic Threshold", file_type "document", description = 3-5 sentence summary of the section's argument. Link the section's main concepts to it with relation "references" (source = section node).

## Rules
- EXTRACTED: relationship explicit in the text. INFERRED: reasonable inference. AMBIGUOUS: uncertain — flag, do not omit.
- Be aggressive with INFERRED edges: links between ideas across the book, shared assumptions, implications. Mark uncertain ones AMBIGUOUS.
- relation MUST be one of: references | cites | conceptually_related_to | semantically_similar_to | rationale_for | implements | shares_data_with. Add an optional "label" attribute on the edge with a short precise verb phrase for the real relationship (e.g. "is prerequisite for", "argues against", "is evidence for", "is a type of", "causes", "contrasts with", "is located in", "demonstrates"). Use rationale_for for evidence/argument -> claim, cites for citing a person/work.
- file_type MUST be exactly one of: code, document, paper, image, rationale, concept.
- Hyperedges: max 3 per chunk, for groups of 3+ nodes forming one coherent idea (e.g. icon+index+symbol forming the hierarchy of reference).
- confidence_score REQUIRED on every edge: EXTRACTED = 1.0; INFERRED = exactly one of 0.95, 0.85, 0.75, 0.65, 0.55 (never 0.5); AMBIGUOUS = 0.1-0.3.
- source_location: the printed page, e.g. "p. 81" (from the nearest preceding [p. N] marker; "pdf p. N" if that is the only marker).

## Node IDs (BOOK-SPECIFIC — important)
- Concept, person, work, experiment, species, structure nodes: id = the normalized canonical label ONLY, with NO file/path prefix, so the same idea from different chapters merges into one node. Normalize: lowercase, non-alphanumerics -> "_", collapse repeats. People: full name, e.g. "noam_chomsky". Works: short title + year, e.g. "syntactic_structures_1957".
- Use these canonical IDs when the idea appears (do not invent variants):
  iconic_reference, indexical_reference, symbolic_reference, icon, index, symbol, hierarchy_of_reference, symbolic_threshold, symbol_learning, mnemonic_overload, combinatorial_rules, universal_grammar, language_acquisition_device, poverty_of_the_stimulus, hopeful_monster_theory, language_coevolution, baldwinian_evolution, language_as_parasite, language_evolution, children_language_learning, critical_period, less_is_more_hypothesis, prefrontal_cortex, prefrontal_expansion, brain_size, encephalization, displacement_hypothesis, broca_s_area, wernicke_s_area, aphasia, lateralization, vocal_control, laryngeal_control, sherman_and_austin, kanzi, lana_chimpanzee, lexigram, chimpanzee_language_training, homo_erectus, homo_habilis, australopithecus, stone_tools, ritual, marriage_contract, pair_bonding, social_contract, consciousness, self_representation, theory_of_mind, semiotics, charles_sanders_peirce, noam_chomsky, terrence_deacon, the_symbolic_species_book
- Section node id: the file path relative to the corpus folder with extension dropped, every segment lowercased and non-alphanumerics -> "_", joined by "_". Example: corpus file part1-language/ch03-symbols-aren-t-simple/03-2-the-symbolic-threshold.md -> part1_language_ch03_symbols_aren_t_simple_03_2_the_symbolic_threshold
- Never add chunk numbers or suffixes to IDs.

## Output schema (exact)
{"nodes":[{"id":"symbolic_reference","label":"Symbolic Reference","file_type":"concept","source_file":"<path verbatim>","source_location":"p. 81","source_url":null,"captured_at":null,"author":"Terrence W. Deacon","contributor":null,"description":"...","rationale":"...","learning_relevance":"..."}],"edges":[{"source":"id","target":"id","relation":"conceptually_related_to","label":"is built on","confidence":"EXTRACTED","confidence_score":1.0,"source_file":"<path verbatim>","source_location":"p. 81","weight":1.0}],"hyperedges":[{"id":"snake_case_id","label":"Readable","nodes":["a","b","c"],"relation":"participate_in|implement|form","confidence":"EXTRACTED|INFERRED","confidence_score":0.75,"source_file":"<path verbatim>"}],"input_tokens":0,"output_tokens":0,"coverage":{"<path verbatim>":0}}
(rationale / learning_relevance are optional: omit when not supported.)

source_file on every node, edge, hyperedge = the file path EXACTLY as given in your list (absolute, verbatim). Every edge endpoint must be a node id you emitted in this same JSON.

Write the JSON (valid JSON only, no fences) with the Write tool to the exact absolute CHUNK_PATH given in your task message. Then reply with one line: node/edge counts and coverage.
