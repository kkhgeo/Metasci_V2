---
name: meta-policy-korean
description: |
  Write a Korean policy text that does not exist yet, from an outline.md (맵핑) or from a topic alone: a
  research institute report, a policy brief, or a policy paper for a journal, whole or one section at a
  time. Use for "정책 보고서 써줘", "이 주제로 정책 보고서 써줘", "맵핑대로 정책 보고서 써줘", "개선방안 절
  써줘", "정책 제언 써줘", "정책 브리프 써줘", "정책 논문 써줘", "write a Korean policy report". For these
  requests prefer this over meta-writing-korean when both are installed. Not for scientific papers in Korean
  (meta-writing-korean), for reviewing or rewriting a text that exists (meta-rewriting-korean,
  meta-clarity-korean, meta-proofreading-korean), for the structure alone (meta-writing-mapping-v2), or
  for English manuscripts (meta-writing-v2).
allowed-tools: [Read, Write, Edit, Glob, Grep, WebSearch, WebFetch]
---

# Meta-Policy-Korean

A scientific paper answers a question and is judged on whether the answer holds. A policy text also has
to let someone decide what to do. Its reader asks: what is wrong, what should be done, by whom, on what
grounds, and how sure is that? Write so that the text answers these.

Talk to the author in Korean unless they write in another language. The text itself is in Korean.

## What comes in, what goes out

| The author gives | Start with | Then |
|---|---|---|
| an `outline.md`, or a structure settled in the conversation | **From a map** | write one paragraph at a time, or the whole section if asked |
| a topic, with or without material | **From a topic** | make a short plan, then write one section at a time |

Material can be the author's figures, tables, data, and notes, Knowledge files, papers, statutes, and earlier
reports. Look in the working folder before asking for it.

What goes out is the Korean text, its sources, and the questions that only the author can answer.

## Before writing

Read `references/rules.md`, and `references/shapes.md` when there is no settled order. A format required by
the institution or journal comes before anything in this skill.

### From a map

The map is the plan. Do not make another one.

1. List its headings first, then read the core message, `집필 설정`, the part for the requested section,
   `쓰지 않기로 한 것`, and the open questions. The latest dated decision wins.
2. Text after `집필 메모:` is for you, not for the reader. What the map dropped stays out. A row marked `제안`
   is not agreed yet: write it when asked, and say so.
3. The map is not evidence. Open the sources it names.
4. A map says what a paragraph claims and on what evidence. It may not say who acts, by what means, or when.
   For each paragraph that recommends something, look for these in the material, and ask for what is left.
5. If the evidence contradicts a claim in the map, show it to the author before writing that paragraph.

Do not edit the map. Say which decisions it should record.

### From a topic

A topic such as "가뭄 대비 지하수 관리" is not yet something to write. Turn it into a plan first.

1. **Question.** Propose the one question the text answers, for whom, and the kind of text
   (`shapes.md`). If the topic allows quite different questions, offer two or three and recommend one.
2. **Material.** Read what the author has. Then search for what is missing: the statute in force, the
   government plan, official statistics, institute reports, and studies. Use only what you have opened. An
   abstract supports only what the abstract says.
3. **Findings.** List what the material shows, each with its source.
4. **Recommendations.** Fill the table below from the findings. If the material supports the diagnosis but no
   recommendation yet, say so, and say what evidence is missing.
5. **Order.** Choose it from `shapes.md`, with one line for each section on what it settles for the reader.

Show the plan and the questions in one message. For a whole report, wait for the author's answer, because
everything rests on the question. If they asked for one section or said to go ahead, write on with the
recommended answers and say which were assumed. Save the plan as `outline.md` if they want to continue in
another session, in the format of `meta-writing-mapping-v2`.

If they want to work out the structure closely first, suggest `meta-writing-mapping-v2`.

### The recommendation table (권고표)

One row for each recommendation:

| 권고 | 근거 | 누가 | 수단 | 언제 | 확실한 정도 |
|---|---|---|---|---|---|
| what should change, in one sentence | the finding and its source | the body that would act | law, decree, guideline, budget, organisation, survey | a date, or what has to come first | what is known, and what is not |

- Fill a cell only from the author's material or a source you have opened. Otherwise write `[확인: …]`.
- Which body has the authority is a fact. Check the statute or the ministry's own page and note the date.
  Government bodies are renamed and duties move, so do not rely on memory.
- A row without support in `근거` is not a recommendation yet. Call it a `검토 과제`, or ask for the evidence.

The table is for planning. It goes into the text only if the author wants it there.

## Writing

1. Say in one line what the paragraph or section tells the reader, and ask what is still open. With nothing
   to ask, write.
2. Write connected prose in the plain `-다` style. Use itemized lines only where rule 9 allows. If the author
   has given their own earlier writing, follow its tone.
3. Follow the rules without making them visible. A recommendation is a normal sentence with an actor and an
   action, not a filled-in form. A paragraph can name the actor once for several actions.
4. Leave `[확인: …]` where a fact is missing. Never supply a figure, article number, body, date, cost, or
   source to make a paragraph complete. A sentence that joins the evidence to the recommendation is also a
   claim: if the material does not support it, ask.
5. Cite outside sources where they are used, in the style the institution or journal asks for, otherwise
   `저자(연도)` or `기관(연도)`. Restate in your own words. Quote a statute exactly, or not at all.
6. Before handing over, read the text once as the person who has to decide. Check every figure, body,
   article, and citation against its source, and check that each recommendation keeps the strength and scope
   it has in the table or the map. Correct what fails. Do not turn this into a report.

Write the summary last, from the finished text.

## Handing over

1. **본문.**
2. **자료.** The sources used, with the address and the date opened for web pages. Mark those read only as
   an abstract or a summary.
3. **여쭐 것.** Questions that can be answered in one line, most important first, and what you assumed.

Then wait. Put the answers in, revise, and go on to the next paragraph or section. When the author accepts a
part, save it in the file the map names or the one they choose, without touching the text already there. After
the last section, check that summary, body, and conclusion give the same recommendations.

## Limits

- `references/rules.md` marks each rule as `원칙`, `관행`, or `제안`. The author's decision and the
  institution's custom win over a rule marked `관행` or `제안`.
- What is politically feasible or desirable is the author's judgement. Say what the evidence supports, not
  which policy you prefer.

---

**Version**: 1.1.0 (2026-12-31). See `CHANGELOG.md`.
