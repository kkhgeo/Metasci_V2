---
name: extraction-style-v2
description: |
  Build a reusable style corpus from reference papers (PDF): one folder per paper with clean text by
  section, every word and recurrent phrase counted by script, sentence frames, argument structure, a
  style vocabulary, and a one-page Style Card. Use when the user wants to extract style or structure
  from papers, or words, phrases, or terms: "스타일 추출", "문체 추출", "이 논문들 스타일 뽑아줘",
  "구조 분석", "단어 추출", "어휘 추출", "표현 추출", "용어 추출", "용어집", "extract style",
  "lexical bundle", "n-gram", "term extraction". meta-styling-v2 and meta-review-v2 read the result.
  Prefer this over extraction-style when both are installed. Not for what a paper claims or cites
  ("지식 추출": extraction-knowledge-v2) or for applying a style to a draft (meta-styling-v2).
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, Agent]
---

# Style extraction

Build a **style corpus**: one folder per paper, always with the same files, so that another skill finds
things by path. Talk to the user in their language. Write the corpus files in English.

```
Stage 0  prep.py, number.py   PDF → sections/, numbered.txt, manifest.json
Lens A   structure            → logic.md, anchors.txt
Lens W   words and phrases    → wordlist.tsv, phrases.tsv, style-vocab.md
Lens T   technical terms      → glossary.md (only on request)
Lens C   Style Card           → card.md
Finish                        → manifest.json completed, index.md
```

A and W can run in parallel once `numbered.txt` exists. T needs W's two scripts. C comes last, because
it selects from A and W.

## Principles

- **Scripts count; you judge.** Words and phrases are counted completely, by script. Never write a
  number you did not get from a script or a file.
- **Complete in the count files, selective in the style files.** Most of a paper's vocabulary is its
  subject (*nitrate*, *aquifer*) and is no use in another manuscript. It stays in `wordlist.tsv`,
  `phrases.tsv`, and the glossary, and does not enter `style-vocab.md` or `card.md`.
- **Imitate the type of sentence, never its wording.** Sentence types recur; exact wordings hardly
  ever do. In one paper, 190 of 193 frames occurred once.
- **A number describes; it is not a target.** Compare a draft's section with the same section of a
  paper, never with a whole-paper figure or with `body.txt`, which includes the abstract.
- **Quotations are verbatim and carry `[P#-S#]`**, copied from `numbered.txt`.

## Inputs

- **Papers**: PDF or text. Korean papers are experimental: read `references/lens-korean.md` as well,
  and never mix languages in one corpus.
- **Corpus root**: the folder that holds `papers/`. Use the one the user names or the one in the
  working folder. Otherwise ask.
- **Slug**: `author-year-topic` in lowercase ASCII, such as `kim-2015-nitrate-iso`. Make it yourself.

**Adding to an existing corpus.** Look at `prep_version` in the manifests already there. Version 2
reads and counts differently from version 1, so the two cannot be compared. If they are mixed, tell the
user before starting, and offer to extract the old papers again.

## The paper folder

```
<corpus>/
├── index.md
└── papers/<slug>/
    ├── source.pdf  body.txt  sections/{A,I,M,R,D,C}.txt
    ├── paragraphs.tsv  numbered.txt      shared addresses
    ├── logic.md  anchors.txt             Lens A
    ├── wordlist.tsv  phrases.tsv  phrase-functions.tsv  style-vocab.md    Lens W
    ├── glossary.md                       Lens T, when run
    ├── card.md                           Lens C
    └── manifest.json                     entry point
```

The `.stats.json` files beside the two count files hold their totals. `D` and `C` exist only when the
paper has those sections.

## Steps

Run scripts from this skill's folder. Read each reference file when you reach its step.

### Stage 0

Read `references/stage0-prep.md`. Run `prep.py`, check the split it prints, run `number.py`, and correct
the paragraph breaks. Everything after this rests on it, so do not go on with a split you have not
checked.

### Lens A: structure

Read `references/lens-architecture.md`. Write the structure map, what each paragraph does and how it
leads to the next, representative sentence chains, and a frame for every sentence. Then count the frame
anchors. The count also catches misquotations.

### Lens W: words and phrases

```bash
python3 scripts/wordlist.py <corpus-root>/papers/<slug>
python3 scripts/phrases.py  <corpus-root>/papers/<slug>
```

Read `references/lens-vocabulary.md`. Label the function of each lexical bundle, merge the labels with
`phrases.py --functions`, and measure the style words by section.

### Lens T: technical terms

Only when the user asks for terms or a glossary. Read `references/lens-terminology.md`. Otherwise set
`manifest.glossary` to `{"run": false}`.

### Lens C: Style Card

Read `references/lens-card.md`. Select what a reviser can act on, in under 200 lines. Anything that has
a home in another file is cited, not copied.

### Finish

Read `references/manifest.md`, fill the fields that are still `null`, and add the paper to `index.md`.
A manifest that still holds `null` is an unfinished extraction. Then tell the user which papers were
extracted, how each was split, anything you had to mark or could not assess, and where the corpus is.

## Several papers

Give each paper to its own agent and ask for the manifest summary only, so that the papers' text stays
out of this conversation. Without agents, do them one after another.

Cards are never merged. For three or more papers, `extraction-style-synthesis-v2` counts across them. Do
not start it yourself.

## When only part is wanted

| Request | Do |
|---|---|
| Structure or argument only, for example for `meta-review-v2` | Stage 0 and Lens A without the frame catalog (A.4, A.5). Say in `logic.md` §E that it was not run, and leave the other fields `null` |
| Words, phrases, or terms only | Stage 0 with `prep.py`, the two Lens W scripts, and Lens T if terms are wanted |

Say in the report that the folder is not yet a complete corpus entry.

---

**Version**: 4.0.3 (2026-12-23). Reworked from extraction-style 3.1.0. See `CHANGELOG.md`.
