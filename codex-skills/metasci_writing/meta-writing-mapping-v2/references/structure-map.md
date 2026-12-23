# Interactive structure map

Read only when the author asks to see the structure as a map ("구조 지도", "단락 연결을 지도로", "구조
시각화", "HTML 지도"). It adds to the diagram, table, and descriptions of `map-format.md` and does not
replace them. The manuscript and `outline.md` stay the source. The map is a tool for reading them.

Each paragraph is a card, in reading order from top to bottom. Arcs on the left show which paragraph
rests on which. Citations are in the right column. An arc that runs upward is a **forward reference**: it
rests on a paragraph not yet read. A section board sums the links between sections.

## Who does what

- **You write `structure-map.json`:** roles, topic sentences, links and their evidence, main claims,
  citations, and where terms are defined. These need reading.
- **`scripts/structure_map.py` does the rest:** checks the format, compares it with the manuscript
  (topic sentences verbatim, signal words present, first use of terms), computes the checks, and builds
  the HTML. It judges no meaning.

A link is an **interpretation**, so each carries the address of its evidence (`at`) and its certainty
(`basis`). Links with a signal in the text are drawn solid, inferred ones dotted.

| Kind | `source.kind` | When | Text on the card | Basis of links |
|---|---|---|---|---|
| Draft map | `draft` | There is a manuscript | The author's topic sentence, verbatim | `at` address with `explicit` or `inferred` |
| Plan map | `outline` | Before a draft, from the agreed map | The sentence in the `말하는 바` column | `planned`, no address |

A plan map shows forward references and unanswered questions before writing. It does not show that the
study has established the plan.

## Steps

1. **Text.** Take the paragraphs in scope, but number them as in the whole manuscript. If the
   manuscript is not Markdown or plain text, save a copy **without changing the wording** as
   `structure-map.draft.md`. Separate paragraphs by a blank line. Heading lines (`#`) and HTML comments
   are not counted, and the script counts the same way. Leave out captions, tables, and equations.
2. **Addresses.** Paragraphs run `P1, P2, …` through the manuscript. Sentences restart at `S1` in each
   paragraph. An address is `[P#-S#]`, as in extraction-logic.
3. **Sections and paragraphs.** Give each section a `type`: introduction, methods, results, discussion,
   conclusion, abstract, or other. For each paragraph:
   - `role`: a function tag such as Background, Gap, Purpose, Study-Area, Procedure, Finding, Pattern,
     Interpretation, Mechanism, Limitation, or Conclusion. Make a new one if none fits. Mark a
     paragraph that sets a question as Gap, Question, Purpose, or Hypothesis, so that the checks can
     follow it.
   - `topic` and `topic_at`: the sentence that states the point, **copied verbatim**. If there is none,
     use the first sentence and tell the author, because that is information about the structure.
   - `sentences`: how many.
   - `to_next`: relation to the next paragraph of the same section, and the signal word. Use
     Continuation, Contrast, Cause-Effect, Specification, Generalization, Sequence, Concession,
     Problem-Solution, Evidence-Claim, or Question-Answer. If neither can be read, write
     `{"relation": "none"}`. Omit it for the last paragraph of a section.
4. **Links between distant paragraphs.** This is the heart of the map. For each paragraph, ask: *which
   other paragraph must be read first to understand or accept this one?* `from` is the paragraph rested
   on, and `to` is the one built on it.

   | `kind` | Meaning | Typical case |
   |---|---|---|
   | `evidence` | A result or observation in `from` supports the claim in `to` | result → interpretation → conclusion |
   | `method` | The result in `to` comes from the procedure, design, or data in `from` | method → result |
   | `premise` | `to` uses a definition, assumption, or earlier interpretation from `from` | definition → use |
   | `contrast` | `to` opposes `from` or shows its limit | prior work → gap |
   | `answers` | `to` answers the question, gap, or purpose in `from` | gap → discussion, conclusion |
   | `motivates` | `from` establishes the need for `to` | background → gap |
   | `continues` | The same discussion goes on, and no other relation fits | background → background |

   - `explicit`: the sentence at `at` contains words that show the link, such as "this slope",
     "Section 2.3", a defined term, a repeated value, or a connective. Copy them into `signal`.
   - `inferred`: judged from content. Give the reason in one line in `note`. Many inferred links mean
     that the reader must fill in the relations.
   - `at` is the sentence in `to` where the dependence shows.
   - Record only what the reader needs. A shared topic is not a link. A result usually has a `method`
     link, and an interpretation an `evidence` link.
   - **Do not add a link to pass a check.** A link that cannot be read is absent, and the finding it
     causes is information.
   - Record links to later paragraphs too. Add `"forward_ok": true` only if the text announces it
     ("discussed in Section 4").
5. **Main claims.** List in `main_claims` the paragraphs the manuscript arrives at, and compare them with
   the core message. If that depends on what the author intends, ask. Leave it empty if the scope has
   none.
6. **Citations and terms.** `citations` holds each source with its addresses and role (support,
   comparison, method, contrast). `terms` holds key concepts and abbreviations with the sentence that
   defines them. The script finds the first use.
7. **Check and build**, in the working folder:

   ```
   python "<skill-dir>/scripts/structure_map.py" build structure-map.json --text structure-map.draft.md
   ```

   With an error, no HTML is made: fix it and run again. If a topic sentence does not match, copy it
   again from the text. Read the warnings and judge them; a sentence-count warning often comes from an
   abbreviation. `check` runs the checks without HTML. For a plan map, leave out `--text`.
8. **Judge and report.** The findings are **candidates**. Judge each by the criteria files, and drop one
   with its reason if the order is valid or the material lies outside the scope. Report the rest in
   sentences, naming the paragraph with its address once: "초고의 셋째 단락(P7)". Give the file path, and
   say that opening the HTML in a browser lets the author click cards and findings.

## Checks

A check runs only when both sides are in the map.

| Code | Finds | Level | Judge by |
|---|---|---|---|
| `forward-reference` | A link to a later paragraph | 중요 for evidence, method, premise; otherwise 확인 | `across_sections.md` 7; `common.md`, information in time |
| `term-before-definition` | A term used before it is defined | 중요 | the same |
| `unanswered-question` | A gap, question, or purpose with no `answers` link to discussion or conclusion | 중요 | `across_sections.md` 1 |
| `result-without-method` | A result with no `method` link | 확인 | `across_sections.md` 2 |
| `orphan` | A paragraph with no path to a main claim | 확인 | `across_sections.md` 6; `common.md`, what is lost |
| `weak-transition` | Neighbouring paragraphs with neither signal nor link | 확인 | `common.md`, what each part does |
| `cycle` | Paragraphs that rest on each other, contrast excluded | 확인 | `across_sections.md` 5 |
| `overloaded` | Five or more paragraphs rest on it, and it has eight or more sentences | 참고 | the paragraph's role |

## Data format

`assets/example-map.json` is a complete example, for the invented manuscript `assets/example-draft.md`.

| Field | Required | Content |
|---|---|---|
| `$schema` | yes | `"metasci/structure-map@1"` |
| `title` | | Title of the map |
| `source` | yes | `{ "kind": "draft" \| "outline", "file": "…" }` |
| `main_claims` | | Paragraph ids |
| `sections[]` | yes | `{ id, label, type }` |
| `paragraphs[]` | yes | In reading order: `{ id: "P#", section, role, topic, topic_at, sentences, to_next }`. No `topic_at` in a plan map |
| `links[]` | | `{ from, to, kind, basis, at, signal, note, forward_ok }`. A draft map needs `at`, and `explicit` needs `signal` |
| `citations[]` | | `{ key, at: ["P#-S#"], role }` |
| `terms[]` | | `{ term, defined_at, first_used_at }`. With `--text`, the first use is looked up again |

## Files and sharing

The working folder gets `structure-map.json`, `structure-map.html`, and, if needed,
`structure-map.draft.md`. Do not change `outline.md` or the manuscript. The HTML is one file that works
offline.

The map contains **sentences of an unpublished manuscript**. Do not upload or share it unless the author
asks. If they ask to publish it as an Artifact, first say that the sentences will be stored in their
claude.ai account.

## Updating

Read again only the paragraphs that changed. If paragraphs were added or removed, renumber every address
from the manuscript and carry the links over by content. Tell the author which findings are solved and
which are new.
