# Stage 0: prep and numbering

Two scripts turn one paper into the shared inputs every lens reads. No lens reads the PDF's text.
Page images are for symbols only.

```bash
python3 scripts/prep.py <paper.pdf> --slug <slug> --out <corpus-root>
python3 scripts/number.py <corpus-root>/papers/<slug> --propose
#   correct paragraphs.tsv
python3 scripts/number.py <corpus-root>/papers/<slug>
```

`prep.py` needs a PDF extractor: `pip install pypdfium2` (preferred). It also uses `pypdf` and
`pdftotext` when they are installed. On Windows, `py` may be the command instead of `python3`.

## prep.py: text and sections

It writes `source.pdf`, `body.txt`, `sections/*.txt`, and `manifest.json` with the judgment fields
`null`. Before writing, it

- reads the PDF with every extractor installed and keeps the least damaged text. On one Science
  Advances paper, `pypdf` glued words together and lost 84% of *the, of, and, in*.
- folds printer's ligatures, which otherwise make *significant* count as 0
- rejoins words split at a line end, keeping `long-term` and `pre- and post-`
- removes running headers, footers, and page numbers
- removes references, acknowledgements, funding, data availability, declarations, and licence text

Section IDs are `A I M R D C`, the same in file names, table columns, and manifest keys. `A` is the
title, authors, and abstract. It never enters a body figure. Sections are found in any printed order,
including Methods at the end or after the references. A site description printed before the Methods
heading goes to `M`. A combined "Results and discussion" is `R`, with no `D`.

### Read what it prints

Run with `--dry-run` first. Check that

1. every section starts at its own heading (the line is shown in « ») and ends in the author's prose
2. no line says `CHECK`. "R has no Discussion heading after it" means that a Discussion with an
   unusual title may be sitting inside `R`
3. the sizes are plausible. A Methods of 300 characters is a wrong split
4. the removed header lines are headers

### When it stops

| Message | Do |
|---|---|
| Section not found | Mark that section only: `--marks "R=3. Evaluating the effectiveness"`. The others are still detected. Separate marks with `;` |
| Introduction not found | The paper has no heading for it. Mark its first words: `--marks "I=Groundwater, a vital freshwater"` |
| A mark matches several places | Use a longer text, or `TEXT#2` for the second match listed |
| The text is damaged | Install `pypdfium2`, or give the paper as a `.txt` file |
| Almost no text layer | A scanned paper. Stop; its style cannot be read |

For a paper organised by theme, map its headings to the IDs by what each part does. If it has no
Methods or no Results at all, say so and leave it out of the corpus. Do not mark an arbitrary place to
get past the check: every per-section figure would be wrong, and nothing would show it.

## number.py: one set of addresses

Every quotation carries `[P#-S#]`, and that address joins `logic.md`, `style-vocab.md`, and `card.md`.
So the paper is numbered once, here, and the lenses copy the address from `numbered.txt`.

A PDF does not record where paragraphs begin. `--propose` writes a guess to `paragraphs.tsv`, one row
per block: section, kind, first words. In a test on 13 papers the guess was often several paragraphs
off per section, so correct it against the page images:

- add a row where a paragraph break was missed, and delete a row that cuts a paragraph in two. The
  first words are copied from the section file, enough of them to be found once after the previous row
- set the kind: `text` gets a number; `heading`, `caption`, `table`, and `other` (an e-mail line, an
  equation, a figure label) stay in place without one
- a paragraph that continues after a figure or a page break is one paragraph. If a caption sits in the
  middle of it, give the continuation its own `text` row and note this in `logic.md`

Then run it again without `--propose`. It refuses a row it cannot find. Paragraphs run `P1` to `Pn`
through the paper in printed order; sentences restart in each paragraph; the abstract is not numbered.
After the lenses have started, do not change `paragraphs.tsv`: the addresses already quoted would move.

## Known limits

- Captions, tables, and figure labels stay in `sections/*.txt` and are counted. Among the test papers
  they made up roughly a tenth to a third of the words of most Results sections, and
  over two thirds in one with large tables. Before reporting a
  high count, look at where it comes from in `numbered.txt`.
- A citation number set as a superscript can stay attached to a word (`activity57`).
- Symbols such as δ¹⁵N lose their form. Take them from the page images and never count them.
