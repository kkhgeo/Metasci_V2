---
name: extraction-knowledge-v2
description: |
  Extract what a research paper found and what it cites from others, from its PDF, into a knowledge
  file that a manuscript can be written from. Every claim carries the sentence it came from, its page,
  and its source, and a script checks them against the PDF. Several papers go into one Knowledge_{topic}
  folder with an index. Use for "지식 추출", "논문 분석", "Knowledge 저장", "이 논문에서 근거 뽑아줘",
  "knowledge extraction". Prefer this over extraction-knowledge when both are installed. Not for
  wording, sentence frames, or paragraph structure (extraction-style-v2), or for writing from the
  extracted files (meta-writing-v2).
allowed-tools: [Read, Write, Edit, Bash, Glob, Grep, Agent]
---

# Extraction Knowledge V2

A knowledge file answers two questions about one paper: what did it find, and what does it say others
found. The author later writes from this file without opening the PDF again, so each row has to be true
to the paper and easy to find in it.

Talk to the author in their language, Korean by default.

## What makes a row good

- **It says what the paper says.** Keep the hedge (`may`, `suggests`), the scope (which site, period,
  sample), and the direction. A claim that got stronger on the way into the table becomes a wrong
  citation in the manuscript.
- **It has a quotation.** Copy the words that carry the claim from the page text, not from memory. Every
  number in the claim is in the quotation.
- **It names the right source.** A sentence with a citation belongs to the cited work. A sentence about
  the paper's own data belongs to the paper. When one sentence holds both, make two rows. When you
  cannot tell whose result it is, leave it out and tell the author.
- **It says something.** A citation that supports no statement ("many studies have examined this [3–9]")
  is not a claim. Leave it out.

One row holds one claim. Several works cited for the same claim share its row.

## Steps

**1. Settle the scope.** You need the PDF and a topic for the folder name. If the author names no topic,
take one from the paper and say which. If they name no section, read the whole paper. If they name
sections, extract only those and record it under Scope.

**2. Get the page text.**

```bash
python3 scripts/knowledge.py text paper.pdf --out <temporary folder>/paper.txt
```

It marks each PDF page. If it warns that there is almost no text, the PDF is a scan: read the pages as
images and tell the author that the quotations could not be checked by the script. Look at the PDF
itself for tables and figures, because their layout is lost in the text.

**3. Read `references/format.md`, then read the whole paper and write the file.** Work through the paper
paragraph by paragraph, in order, and take both kinds of claim as you go. Start with the paper's own
findings: they are the reason the author will cite it. Read captions and tables as well as the text.
For numbered citations, take author and year from the reference list.

Save to `Knowledge_{topic}/{Author}{Year}.md`, for example `Kim2023.md`. If that name belongs to another
paper, add a word from the title: `Kim2023_nitrate.md`. If the file is for the same paper, you are
extracting it again: keep everything under My Notes exactly as it is, and tell the author before
replacing rows they may have edited.

**4. Check it.**

```bash
python3 scripts/knowledge.py check Knowledge_{topic} Kim2023.md
```

It looks up every quotation and page in the PDF, compares the numbers, checks that each source is in the
paper, and writes `index.md` with the counts. Correct what it reports from the PDF, never by loosening
the quotation until it passes, and run it again. When a report is a false alarm, such as a value you
converted, leave the row and tell the author.

The script cannot tell whether the claim means what the quotation means. Read the rows once more for
that yourself, first the ones with a hedge, a comparison, or a value.

**5. Report.** Give the file, how many own findings and cited claims it holds, the three or four findings
that matter most for the author's topic, and anything you left out, could not read, or were unsure of.
Say that claims cited from others are second-hand: before one goes into a manuscript, the cited paper
itself should be checked.

## Several papers

Give each PDF to its own agent when agents are available, otherwise work one at a time. Each agent gets
the PDF path, the folder, the file name, and the paths of this file and `references/format.md`, and does
steps 2 to 4, with `--no-index` added to `check` so that agents do not write the index at the same time.
Decide the file names yourself first, so
that two papers by the same author and year do not overwrite each other. When all are done, run
`check Knowledge_{topic}` once for the whole folder. It also reports a paper that was extracted twice.

## On request only

- **Research questions.** When the author asks, add `## Research Questions` before My Notes. Each one
  names the rows it comes from.
- **Files in the older format** (no Quote column) stay readable and are listed in the index as "old
  format". Extract them again only when the author asks.

**Version**: 2.0.0 (2026-12-23). Reworked from extraction-knowledge. See `CHANGELOG.md`.
