# Evidence from the corpus

How to find what the reference papers do, and how much of it is enough for an edit.

## 1. Which papers, and where the counts come from

**Counts use every paper that has the draft's section.** `S` is the section: `I M R RD D C`. A draft
whose Results and discussion are one section is `RD`. Never mix `R` and `RD`.

| Papers with the section | Count with |
|---|---|
| Corpus of three or more papers | `synthesize.py <corpus-root> --lookup "<draft wording>" --lookup "<other wording>"` in the scripts folder of `extraction-style-synthesis-v2`. It counts the section files, so it needs no synthesis. It prints papers per section, and per journal |
| Corpus of one or two papers, or that skill is missing | `python3 scripts/quant_check.py count --items items.txt <paper>/sections/<S>.txt`, one paper at a time |

Do not count by hand. Never count in `body.txt`, which includes the abstract.

**The synthesis layer** saves work when the corpus has one. Run `synthesize.py <corpus-root> --check`.

| Answer | Use |
|---|---|
| `FRESH` (0) | The tables, `style_profile.md`, and `synthesis/profile/<S>.md` |
| `PROFILE OUT OF DATE` (3) | The tables only |
| `STALE` (1), `ABSENT` (2) | Neither. Use `--lookup` and the papers' own files |

Say which it was. Never build or rebuild it here. Tell the author that `extraction-style-synthesis-v2`
does, if the corpus is large enough to gain from it. Treat a statement in a profile as a pointer: open
the table row or the passage before an edit rests on it.

**Read two or three papers closely**, chosen by the first rule that applies: the papers the author
named; the comparison papers in the profile, §7, those of the target journal first; papers of the
target journal whose section has the same form; papers whose section has the same form. Read all of a
corpus of up to three papers. If no paper has the draft's section, say so, and leave out whatever
depends on the section.

## 2. What to compare

Look at what bears on this draft. There is no table to fill. In each paper look for the headings by
name, and read only the part you need.

| Compare | Where in `papers/<slug>/` |
|---|---|
| What each paragraph does, and in what order | `logic.md` §C |
| How a paragraph or section closes | `logic.md` §C, §F, then the last sentences in `numbered.txt` |
| How sentences build on each other | `logic.md` §D, which covers only representative paragraphs |
| Sentence frames for the same job | `logic.md` §E, §F; across papers `synthesis/frames.tsv` |
| Reporting verbs, and what each is kept for | `style-vocab.md`; `synthesis/reporting-verbs.tsv` |
| Recurrent phrases for a job the draft does in other words | `phrases.tsv`, rows with `bundle = yes` and `topic = no`; across papers `synthesis/phrases.tsv` |
| Hedges, connectives, self-mention, register | `style-vocab.md`; across papers `synthesis/function-words.tsv` |
| What the papers do not do | `card.md`, Red flags; check each before relying on it |
| Whether a word is subject vocabulary | `glossary.md`; `class = other` in `wordlist.tsv`; `topic = yes` in `phrases.tsv` |

Filter the tables. Never load one whole. Record each finding with its paper, address (`[P#-S#]`), and
what was counted. A missing file means "not assessed". It does not stop the run.

- `wordlist.tsv` leaves out function words such as `however`, `thus`, and `may`, and `phrases.tsv` leaves
  out what occurs once. Absence from either file is not a zero. Count it.
- `find*` does not match `found`, and a count does not tell a reporting verb from another use. Look at
  the occurrences that matter.
- A feature missing from the paragraphs you read is missing there, not from the paper.
- Phrases may come from tables and captions, which are in the section files. Look at the passage.

## 3. When the evidence is enough

First name the kind of edit. Each kind has one test.

### Substitution: a wording is replaced by another that does the same job

`consequently` by `thus`, `compared with` by `compared to`, `Figure 2` by `Fig. 2`. Count **both**
wordings in the section and compare them with each other. Papers that use neither are on neither side.

| Papers with the section | Apply when |
|---|---|
| Three or more | at least three papers use the corpus wording, and at least twice as many as use the draft's |
| One or two | every one of them uses the corpus wording, and none uses the draft's. Report it as the choice of these papers, not as a norm |

- With a target journal, its papers must not lean the other way.
- If neither wording clearly leads, the draft's stands. Report the pair only if the author may care.
- The two must do the same job here and be equally strong. `most` and `the majority of` are not always
  the same. `as a result of` states a cause, so it cannot replace a mere sequence.
- A phrase that carries the writer's stance (`participant` in `phrases.tsv`) is not added or removed.

### Structure: the order of paragraphs or sentences, a frame, a way of closing

Give the number of papers that do it, out of those looked at.

| Share of the papers with the section | It is |
|---|---|
| Two thirds or more, of at least six papers | a habit of the corpus |
| Between one third and two thirds | a split. The target journal or the author settles it. Otherwise report it and leave the draft |
| Less than one third, or fewer than six papers | a choice of the papers that make it, named as theirs |

A choice of the papers read closely may be applied when it passes the three questions in `SKILL.md`,
step 4. Its report says "a choice in these papers". If you saw it only in those papers, do not call it a
habit of the corpus.

### Insertion: a word the draft does not have

A connective, a signpost, a hedge, a booster. That many papers use `however` shows that the word belongs
to the register. It does not show that this sentence needs it.

- A hedge or a booster changes the claim. Never insert one.
- A connective or a signpost is proposed, not applied. Give the exact sentence, the relation it would
  state, and where the draft already expresses that relation. Apply it only if the author asked for
  connectives in this run.

### Consistency: one of the draft's own two wordings is matched to the other

This is not evidence from the corpus. Label it as consistency and name the place it was matched to. If
the choice between the two is not obvious, leave it to the author.
