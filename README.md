# Metasci_V2

Ten agent skills for writing research papers with Claude Code or Codex. They cover the work around a
manuscript: extracting evidence from the literature, planning the structure, drafting a section, reviewing
the argument, and matching the style of reference papers.

The author stays in charge of the content. The skills ask for what only the author can settle, keep claims
tied to their sources, and report what they could not check.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg">
  <img src="docs/workflow-light.svg" width="860" alt="Workflow diagram. Writing: papers to cite become knowledge files, then outline.md, then a section draft, then a review report. Style: reference papers become a style corpus, then section profiles, which are used to revise the draft. Korean text: a Korean draft is proofread with similar corrections from the KOR_V2 collection, which gives a clearer draft and questions for the author. Project folder: rules.md and lessons.md hold the working rules and the lessons from the author's corrections.">
</picture>

*Solid boxes are skills. Dashed boxes are the files they read and write.*

## Skills

Each skill also works on its own. You do not need to run the whole sequence.

### Writing

| Skill | What it does |
|---|---|
| [`extraction-knowledge-v2`](skills/metasci_extraction/extraction-knowledge-v2/SKILL.md) | Extracts from a paper's PDF what it found and what it cites from others. Each claim keeps its original sentence, page, and source, and a script checks them against the PDF. |
| [`meta-writing-mapping-v2`](skills/metasci_writing/meta-writing-mapping-v2/SKILL.md) | Settles with you what each section and paragraph says, in what order, and on what evidence. The plan is saved in `outline.md`. |
| [`meta-writing-v2`](skills/metasci_writing/meta-writing-v2/SKILL.md) | Drafts a section from your figures, tables, and data together with prior literature. With an `outline.md`, it writes one paragraph at a time. |
| [`meta-review-v2`](skills/metasci_writing/meta-review-v2/SKILL.md) | Reviews a draft as a referee would: first whether the argument holds, then whether the sentences are clear. Reference papers are optional. |

### Style

| Skill | What it does |
|---|---|
| [`extraction-style-v2`](skills/metasci_extraction/extraction-style-v2/SKILL.md) | Turns reference papers (PDF) into a style corpus: argument structure, sentence frames, counted words and phrases, and a one-page Style Card per paper. |
| [`extraction-style-synthesis-v2`](skills/metasci_extraction/extraction-style-synthesis-v2/SKILL.md) | Counts a corpus of three or more papers together and writes a style profile for each section. |
| [`meta-styling-v2`](skills/metasci_extraction/meta-styling-v2/SKILL.md) | Revises a draft to follow the corpus, and checks that values, units, citations, and terms are unchanged. |

### Korean text

| Skill | What it does |
|---|---|
| [`meta-clarity-korean`](skills/metasci_writing/meta-clarity-korean/SKILL.md) | Proofreads a Korean paper or report. It repairs only the places where a reader would stop or misread, and asks you for facts the draft leaves out. |

It can back a repair with a similar past correction from KOR_V2, a private collection that is not in this
repository. Without the collection the skill works but cites no cases.

### Project folder

| Skill | What it does |
|---|---|
| [`init-workspace-v2`](skills/metasci_workspace/init-workspace-v2/SKILL.md) | Sets up a research folder with `rules.md`, which you can edit for each study, and `lessons.md`. It also converts folders set up with the older METASCI init skills. |
| [`meta-lesson-review`](skills/metasci_writing/meta-lesson-review/SKILL.md) | Records what your corrections teach in `lessons.md`, and on request points out where new work goes against those lessons. It never writes manuscript text. |

## Language

Manuscript text is written in English, except in `meta-clarity-korean`. The skills talk to you in Korean by default, and the headings in
`outline.md`, `rules.md`, and `lessons.md` are in Korean. The conversation language can be changed in
`rules.md`. You can ask for a skill in English or Korean, for example:

- "Extract the knowledge from this paper" / "이 논문에서 근거 뽑아줘"
- "Write the Results from this outline" / "이 구성대로 써줘"
- "Review the argument of this draft" / "논증 리뷰"
- "Proofread this Korean paragraph" / "국문 교정해줘"

`meta-writing-v2`, `meta-review-v2`, and `meta-styling-v2` do not handle manuscripts written in Korean.
`meta-lesson-review` accepts both languages.

## Installation

You need Git and Node.js.

```
git clone https://github.com/kkhgeo/Metasci_V2 ~/.metasci/Metasci_V2
node ~/.metasci/Metasci_V2/tools/install-skills.mjs --apply
```

This links the skills into `~/.claude/skills/` for Claude Code and `~/.codex/skills/` for Codex. Without
`--apply` it only shows what it would do. The script's messages are in Korean. To update, run `git pull` in
the cloned folder. On Windows, creating links requires Developer Mode or administrator rights.

The skills that read PDFs, `extraction-knowledge-v2` and `extraction-style-v2`, need Python 3 and a PDF
library:

```
pip install pypdfium2
```

The scripts in the other skills use Python 3 alone.

**Without links:** copy the skill folders inside `skills/metasci_writing`, `skills/metasci_extraction`, and
`skills/metasci_workspace` into `~/.claude/skills/`. **On claude.ai:** zip a skill folder and upload it as a
skill.

## Status

This is a new collection. The scripts have been tested, but most skills have not yet been used on a full
manuscript. Check the output as you would check a co-author's draft.

| Skill | Checked so far | Not checked yet |
|---|---|---|
| `extraction-knowledge-v2` | Regression tests; one open-access paper extracted | Scanned PDFs, Korean papers, several papers at once |
| `meta-writing-mapping-v2` | Tests of the structure map script | Use on a real manuscript |
| `meta-writing-v2` | Earlier versions, on one Discussion paragraph | The current version; paragraphs based on figures or data |
| `meta-review-v2` | One Discussion paragraph with its `outline.md` | Several paragraphs, Results with figures, use with reference papers |
| `extraction-style-v2` | Regression tests; text and counts from 13 open-access papers | The steps where the model reads and writes; Korean papers |
| `extraction-style-synthesis-v2` | Regression tests; counts across the same 13 papers | The written section profiles |
| `meta-styling-v2` | Regression tests; the preservation check on 13 papers; one invented paragraph | Use on a real manuscript |
| `meta-clarity-korean` | Tests of its scripts; one invented paragraph | Use on a real manuscript |
| `init-workspace-v2` | Its folder conversion steps, on two test folders | Use in a new session or a real research folder |
| `meta-lesson-review` | Nothing beyond packaging checks | Use in a real session |

## Relation to METASCI

These skills come from [METASCI](https://github.com/kkhgeo/METASCI), a larger collection. Each one is
reviewed and revised before it is moved here. Moved skills carry a `-v2` suffix, so they can be installed
beside the originals. `meta-lesson-review` and `meta-clarity-korean` are new. Changes to each skill are recorded in its `CHANGELOG.md`.

## Development

Edit only `skills/`. The Codex build in `codex-skills/` is generated from it, and both are committed.

```
node tools/build-agent-skills.mjs           # rebuild codex-skills/
node tools/build-agent-skills.mjs --check   # check that the build is current
```

`docs/workflow-light.svg` and `docs/workflow-dark.svg` are the same figure with different colours. Edit both.

## License

[MIT](LICENSE). The writing manual in `meta-writing-v2` quotes published writing guides. Those quotations
belong to their authors and are not covered by this license.
