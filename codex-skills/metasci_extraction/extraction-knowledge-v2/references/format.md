# The knowledge file

One file for one paper. Keep the headings, the column names, and the `- **Label**:` lines as they are:
the check script and meta-writing-v2 look for them. Leave out a category that has no rows.

```markdown
# {Author} et al. ({Year}): {short title}

## A. Paper Information
- **Title**:
- **Authors**: {Family, Initials; separated by semicolons}
- **Year**:
- **Journal**: {name, volume, pages}
- **DOI**:
- **Full Citation (APA 7th)**:
- **PDF**: {path from this folder, e.g. ../papers/Kim2023.pdf}
- **Scope**: {whole paper, or the sections that were read}
- **Keywords**: {3 to 6, comma separated}

## B. Summary (Korean)
- **연구 질문**:
- **자료와 방법**:
- **핵심 결과**:
- **저자들이 밝힌 한계**:

## C. This Paper's Own Findings

| Knowledge Claim | 한국어 번역 | Kind | Quote | Reference (APA) | Section | Page |
|---|---|---|---|---|---|---|

## D. Knowledge Cited from Others

### 1. Theoretical Foundations

| Knowledge Claim | 한국어 번역 | Quote | Reference (APA) | Section | Page |
|---|---|---|---|---|---|

### 2. Empirical Precedents
### 3. Methodological Heritage
### 4. Contextual Knowledge
### 5. Critical Discourse

## E. References
- {full APA entry of every work cited in D, one per line}

## F. Data and Methods
| Item | Value | Page |
|---|---|---|

## G. My Notes
```

(Each category under D has the same table as the first.)

## Columns

| Column | What goes in |
|---|---|
| Knowledge Claim | One English sentence in your own words that stands without the paper: name the place, material, and period instead of "the study area" or "these samples". Keep the paper's hedge and its values with units and uncertainty |
| 한국어 번역 | The same claim in Korean, with the same strength |
| Quote | The words from the paper that carry the claim, usually one sentence. Use … to skip a part. For a table or figure, quote its caption or the cells and name it in Section. Write a vertical bar in the text as `\|` |
| Reference (APA) | `Kim et al., 2015; Lee & Park, 2018`, or `n.d.` for a source without a year. Under Own Findings, the paper itself |
| Section | The paper's own heading, with the figure or table when there is one: `Results, Fig. 3` |
| Page | Page of the PDF file, as in `=== page 4 ===`, not the printed number. `2–3` when the quotation runs over two pages |
| Kind | `result` (measured, observed, or calculated), `interpretation` (what the authors take it to mean), `method` (something new that they offer), `limitation` (what they say it cannot show) |

Kind matters when writing: a result can be stated, an interpretation has to be attributed.

The abstract and the conclusions repeat the findings. Make one row for a finding, from the place that
gives it most fully, usually Results.

## Which category

Ask what the claim is, not which section it stands in.

| Category | The cited work is used for |
|---|---|
| Theoretical Foundations | a concept, definition, mechanism, or model |
| Empirical Precedents | a value, observation, or relationship that somebody measured |
| Methodological Heritage | a method, instrument, equation, dataset, or protocol |
| Contextual Knowledge | the setting: place, geology, history, policy, use |
| Critical Discourse | a disagreement, a gap, a weakness of earlier work |

When two fit, take the first that a writer would search under. An uncited statement by the authors
about a gap or weakness of earlier work is their own judgement: put it under Own Findings as an
`interpretation` if it matters, not under Critical Discourse.

## Data and Methods

Only what the paper gives, one item per line, with its page. For a geochemical paper look for: study
area, sampling period, sample types and numbers, ranges of the main concentrations and isotope ratios,
instruments, reference materials, precision, statistical methods or models, and where the data are
available. Do not write rows for what is missing.
