# Checking that the content is kept

Two checks, in this order. The script sees every item but not its meaning. You see the meaning.

## Gate 1: the script

From the run folder:

```bash
python3 <skill>/scripts/preservation_inventory.py --before 0-draft.prose.txt --after revision.txt \
  --citation-style author-year --output inventory.tsv --terms terms.txt
```

- `--citation-style`: `author-year`, `numeric` for `[3–5]` or `(3, 5)`, or `none`.
- `--terms`: the draft's technical terms from step 3. Leave it out if there are none.
- `--glossary <paper>/glossary.md …`: add it for the closely read papers that have one.

The screen shows only what needs attention. `inventory.tsv` holds every item.

| Result | Do |
|---|---|
| `FAIL` (1): a figure, citation, number, unit, sign, species, or term was lost, added, or changed | Restore it and run again. Never even out a count by adding the item somewhere else |
| `BLOCKED` (2): a passage could not be read reliably | Correct the citation style if that is the cause. Otherwise add the notation to the script with a case in `test_inventory.py`. A look by eye does not replace the check |
| `PASS` (0) | Settle the `REVIEW` rows in Gate 2 |

Two harmless edits also fail: joining repeated references to one figure or source, and restating a
range so that a unit is repeated. Undo them, unless the author allowed that very change before the
check. Then record the row and the permission in `notes.md`, and report the exception. Do not call it
`PASS`.

Before you trust a `PASS`, look through the items in `inventory.tsv`. If a citation or notation of the
draft is not among them, the script did not see it.

## Gate 2: sentence by sentence

Match every sentence of the revision to the sentence or sentences it came from, and confirm:

- each value belongs to the same thing, group, time, and unit. "A = 10, B = 20" turned into "A = 20,
  B = 10" passes Gate 1;
- each citation and figure reference supports the same statement;
- negation, conditions, certainty, cause, direction, and scope are the same;
- nothing was added and nothing left out.

**Every `REVIEW` row needs an answer.** It says that the count of a word such as `not`, `may`, `caused`,
`increased`, `most`, or `three` changed. Find the sentence. If the meaning is the same, note why in one
line in `notes.md`: "`indicates` for `shows` in the caption reference: no change in certainty". If it is
not, restore the original wording.

If you cannot tell what the author meant, keep the original and ask in the report.

Then read the revision once more as prose: do the edits do what they were meant to do, and do the
paragraphs still connect?
