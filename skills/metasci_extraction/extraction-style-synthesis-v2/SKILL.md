---
name: extraction-style-synthesis-v2
description: |
  Count an existing style corpus (three or more papers extracted with extraction-style-v2) across its
  papers: in how many papers each phrase, word, connective, and sentence-frame type occurs, by section
  and venue. Then write one profile per section and name the papers worth reading closely. meta-styling-v2
  reads the result. Triggers: "코퍼스 종합", "스타일 종합", "종합 프로필 만들어줘", "코퍼스 종합 다시
  해줘", "corpus synthesis", "synthesize the corpus". Prefer this over extraction-style-synthesis when
  both are installed. Not for extracting papers from PDF (extraction-style-v2), applying a style to a
  draft (meta-styling-v2), or fewer than three papers.
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, Agent]
---

# Style corpus synthesis

With twenty extracted papers nobody reads them all, so most go unused. This skill adds a layer that
says **what the papers share, counted, and where they differ, named.** Talk to the user in their
language. Write the files in English.

```
Stage 1  synthesize.py   papers/*/  →  synthesis/*.tsv, synthesis.json        a script: exact
Stage 2  profile         tables + cards + logic  →  synthesis/profile/<S>.md, style_profile.md
                                                                              reading: judgment
```

It never opens a PDF, never changes anything under `papers/`, and never rewrites a draft.

## Input

The corpus root is the folder that holds `papers/`. Use the one the user names or the one in the
working folder. Otherwise ask.

- **Fewer than three papers, or Korean papers:** the script stops. Say why.
- **Papers extracted with older scripts:** the script warns. Their counts cannot be compared with the
  others. Tell the user, and ask whether to extract them again or to use `--papers` for the rest.
- **A count file is missing:** the script prints the commands that make it. Ask before running them,
  because they add files to `papers/`.
- **No `logic.md`, because a paper was extracted for its words only:** it counts for words and phrases
  but not for frames. Name it in the report.

## Stage 1: count

Run scripts from this skill's folder. Look at `--check` first when the corpus already has a synthesis.

```bash
python3 scripts/synthesize.py <corpus-root>
```

| File | One row is |
|---|---|
| `papers.tsv` | a paper: venue, year, tokens and frames per section |
| `phrases.tsv` | a sequence of 2 to 4 words found in two or more papers |
| `words.tsv` | a content word. `general` says which fixed list calls it a general word. Empty means unclassified, usually the papers' subject |
| `function-words.tsv` | a connective, modal, pronoun, and so on, including those no paper uses |
| `frames.tsv`, `frame-summary.tsv` | a sentence frame; a frame family in a section |
| `reporting-verbs.tsv`, `measured.tsv`, `notes.tsv` | what each paper's manifest recorded |
| `synthesis.json` | what was read, versions, checks, warnings |

Read the printed summary before going on:

- **Self-check.** The script recounts every per-paper `phrases.tsv`. Any mismatch means that the
  section text or the scripts changed since extraction. Find the reason before writing a profile.
- **Venues.** Spellings that differ only in capitals are joined. An abbreviation beside a full name is
  not. Correct it in the manifest.
- **Warnings.** Do not write a profile on tables with a warning you cannot explain.

What the counts mean:

- Sections are `I M R RD D C`. The abstract is never counted. `RD` is a fused Results and discussion,
  a different kind of text from `R`. Never add the two.
- Tables, captions, and figure labels are still in the section text, mostly in Results. A phrase that
  comes from them (`a and b`) is not style.
- `corpus_bundle` applies published thresholds (Hyland 2008; Biber et al. 1999) and needs three papers.
  With fewer than about ten papers, use the paper count and not this label.
- To name the papers behind a count, or to count one venue in one section, use
  `synthesize.py <corpus-root> --lookup "due to the" --lookup might`. Do not count by hand.

## Stage 2: profile

Read `references/profile_guide.md`. It holds the rules for counts and the layout of the files.

1. Every section that three or more papers have gets `synthesis/profile/<S>.md`. Give each section to
   its own agent, all at once, so that one section's findings do not colour another's. Without agents,
   write them one after another.
2. Run `python3 scripts/check_profile.py <corpus-root>`. Correct every `DIFF`. Read the lines it lists
   as `UNCHECKED` against the papers.
3. Write `style_profile.md` in the corpus root, and run the check again.
4. Add a line for the synthesis to the corpus `index.md` if it has none.

Then tell the user: how many papers and which venues, the sections profiled, the check results and
warnings, three to five of the strongest findings with their counts, the papers chosen for close
reading, and what could not be assessed.

## Rebuilding

```bash
python3 scripts/synthesize.py <corpus-root> --check
```

| Answer | Do |
|---|---|
| `FRESH` (0) | Nothing |
| `STALE` (1): a paper was added, removed, or changed | Stage 1, then Stage 2 |
| `ABSENT` (2) | Stage 1, then Stage 2 |
| `PROFILE OUT OF DATE` (3): tables fresh, profile missing or older | Stage 2 |

After a change, write again every section the changed papers have. For the other sections, put in the
new tables id and run the check. Keep the file if there is no `DIFF`. Before replacing a
`style_profile.md` that names no tables id, which was written by hand or by an older version, move it to
`style_profile.<date>.bak.md`. Ask before replacing a synthesis that was made from a chosen subset.

Never pool two corpora into one table.

---

**Version**: 2.0.1 (2026-12-23). Reworked from extraction-style-synthesis 1.0.0. See `CHANGELOG.md`.
