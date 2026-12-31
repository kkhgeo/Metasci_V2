---
name: meta-policy-korean
description: |
  Plan, write, or review a Korean policy text: a research institute report, a short policy brief, or a
  policy paper for a journal. Unlike a scientific paper, it has to help someone decide, so the skill works
  from a table that ties each recommendation to its evidence, the body that acts, the means, and the
  timing. Use for "정책 보고서 써줘", "정책 보고서 구성 잡아줘", "정책 제언 작성", "정책 제언 점검", "정책
  보고서 리뷰", "정책 브리프", "개선방안 절 써줘", "정책 논문", "Korean policy report". For these requests
  prefer this over meta-writing-korean when both are installed. Not for scientific papers in Korean
  (meta-writing-korean), sentence proofreading (meta-clarity-korean), a named reviewer panel
  (meta-proofreading-korean), or English manuscripts (meta-writing-v2, meta-review-v2).
allowed-tools: [Read, Write, Edit, Glob, Grep, WebSearch, WebFetch]
---

# Meta-Policy-Korean

A scientific paper answers a question and is judged on whether the answer holds. A policy text also has
to let someone decide what to do. Its reader asks: what is wrong, what should be done, by whom, on what
grounds, and how sure is that? Every step below serves those questions.

Talk to the author in Korean unless they write in another language. The text itself is in Korean.

Read `references/rules.md` before any of the three jobs. Read `references/shapes.md` when planning, when
writing a whole section, or when the order of a draft is in question.

## Which job

| The author has | Job |
|---|---|
| material, but no order yet | **Plan** |
| a plan, or a clear request for one section | **Write** |
| a draft | **Review** |

If they ask for a section and there is no plan, make the recommendation table for that section first.
Ask only what would change the result. Otherwise say what you assumed and go on.

## The recommendation table (권고표)

All three jobs use it. It has one row for each recommendation:

| 권고 | 근거 | 누가 | 수단 | 언제 | 확실한 정도 |
|---|---|---|---|---|---|
| what should change, in one sentence | where in the text or the sources the support is | the body that would act | law, decree, guideline, budget, organisation, survey | a date, or what has to come first | what is known, and what is not |

- Fill a cell only from the author's material or a source you have opened. An empty cell is a result:
  write `[확인: …]` and ask.
- Which body has the authority is a fact. Check the statute or the ministry's own page, note the date,
  and say so if you could not. Government bodies are renamed and duties move, so do not rely on memory.
- A row without support in `근거` is not yet a recommendation. Call it a `검토 과제`, or ask for the
  evidence.

## Plan

1. Settle three things: the kind of text, the reader who decides, and the one question the text answers
   for that reader. If the institution or journal has a required format, it comes before anything here.
2. Read the material. List the findings that bear on the question, each with its place.
3. Fill the recommendation table. Look at it from both sides: a recommendation without a finding, and an
   important finding that leads to no recommendation.
4. Choose the order from `references/shapes.md`. Give each section one line that says what it settles for
   the reader.
5. Show the question, the table, the order, and what the author has to decide. Save it to a file if they
   want to write from it later. An existing `outline.md` keeps its format; add the table to it.

## Write

1. Take the section's part of the plan. State which recommendations or findings it carries.
2. Write in prose, in the plain `-다` style. Use itemized lines only where rule 9 allows.
3. Follow the rules, but do not make them visible. A recommendation is a normal sentence with an actor
   and an action, not a filled-in form. A paragraph can name the actor once for several actions.
4. Leave `[확인: …]` where a fact is missing. Never supply a figure, article number, body, date, cost, or
   source to make a paragraph complete.
   A sentence that joins the evidence to the recommendation is also a claim. If the material does not
   support it, ask.
5. Read the result against the table. Each recommendation keeps the strength and scope it has there.
6. Give the text first, then the open items as questions that can be answered in one line.

Write the summary last, from the finished text.

## Review

1. Build the recommendation table from the draft alone. This shows more than reading for faults: the
   empty cells are where the reader cannot act.
2. Go through the rules. Report a place only if you can say what the reader could not decide, or would
   decide wrongly. A rule that is merely not followed is not a finding. The author may have a reason, and
   a review article owes its reader less than a commissioned report.
3. Judge by the kind of text and by how much of it you have seen. In an excerpt, the actor or the
   evidence may stand in a part you were not given. Then ask, and do not report it as missing. Judge a
   published text by the law and the bodies of its own time, and list separately what has changed since.
4. Report:
   - **총평.** Whether the reader can decide from this text, and the one or two things that matter most.
   - **권고표.** As the draft stands, with the empty cells marked.
   - **고칠 것**, most serious first. Quote the passage, say what the reader would miss, and give a
     revision when the draft already holds what it needs.
   - **여쭐 것.** What only the author can settle.
   - **확인하지 못한 것.** Statutes, figures, and sections not checked.
5. Do not correct sentences here. If they get in the way, say so in one line and offer
   `meta-clarity-korean`.

Change the author's file only after they accept the text.

## Limits

- The rules rest on a few guides and two of the author's own articles. `references/rules.md` marks which
  is which. They have not been checked against a set of reports, so present a rule marked `제안` as a
  suggestion.
- The author's wording and the institution's custom win over a rule marked `관행` or `제안`.
- What is politically feasible or desirable is the author's judgement. Say what the evidence supports,
  not which policy you prefer.

---

**Version**: 1.0.0 (2026-12-31). See `CHANGELOG.md`.
