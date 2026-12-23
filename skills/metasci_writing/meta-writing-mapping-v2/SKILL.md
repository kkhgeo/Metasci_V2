---
name: meta-writing-mapping-v2
description: >
  Design or diagnose manuscript structure: section, paragraph, and sentence roles, order,
  evidence, and connections, kept in outline.md. Use for "구성 잡아줘", "단락 배치", "구성 매핑",
  "초고 구조 검토", outlines at any scope, or changes to an existing outline.md
  ("지도에 반영해줘"). On request it also draws an interactive map of paragraph
  dependencies ("구조 지도", "구조 시각화"). Not for prose: a section to be written from the map
  goes to meta-writing-v2, a paragraph to be rewritten to meta-rewriting. Successor to
  meta-writing-mapping: when both are installed, use this one.
metadata:
  version: "3.0.0"
---

# Meta Writing Mapping V2

Settle with the author what each part of a manuscript says, in what order, and on what evidence. The
result is a **map**. `meta-writing-v2` writes from it, often in a later session that has not seen this
conversation, so the map must carry everything that session needs.

Talk to the author in their language, Korean by default, and write the map in it too. Headings and
labels shown in Korean below are used as they are.

## What to read

Read what the scope needs from what is available: the conversation, Knowledge files, papers, data,
figures and tables, drafts, and an existing `outline.md`. An `outline.md` can be long and can hold old
versions, so list its headings first and read the parts that bear on the scope.

| When | Read, under `references/` |
|---|---|
| Any request | `criteria/common.md`, and the file for the section in hand: `title_abstract.md`, `introduction.md`, `methods.md`, `results.md`, `discussion.md`, or `conclusion.md` |
| Making, changing, or saving a map | `map-format.md` |
| The whole manuscript, or a change that reaches other sections | `criteria/across_sections.md`, and the file of each section involved |
| A thesis or a research proposal | `criteria/thesis_proposal.md` |
| The author asks to see the structure as a map ("구조 지도") | `structure-map.md` |

For a combined Results and Discussion, read both of those files.

## Scope

| Request | One row of the map is |
|---|---|
| The whole manuscript | a section |
| A section or a group of paragraphs | a paragraph |
| The order of sentences in a paragraph | a sentence, for that paragraph only |

If the scope is unclear, start at the highest level that fits the material. Go down to sentences only
when asked. A sentence map fixes meaning and order; the wording belongs to the writing skill.

## Steps

1. **Read and find the facts.** Look up in the material whatever it can answer, and do not ask the
   author for it. Done when you can say, for each main claim, what supports it or that nothing you
   have read does.
2. **Set the core message.** Take it from the conversation or the existing map. If there is none,
   propose one in one or two sentences, together with the evidence it rests on, and mark it as
   proposed. Do not stop for approval: show it at the top of the map. If the question has no answer
   yet, write the question instead of a conclusion.
3. **Draw the map.** Choose the parts, their grouping, and their order from this material. The
   criteria describe what a reader needs, not a template. Check the result against `common.md` and the
   section file, then present it as `map-format.md` describes. Where the evidence is enough,
   recommend one arrangement and go on.
4. **Settle the decisions.** Put to the author only what they alone can decide or know. Ask every
   question whose answer does not hang on another open one, together at the end of the map, each with
   the answer you recommend, so that "네" is enough. Ask what depends on those answers next time.
5. **Update.** Show what changed and why, and say if it reaches another section. Show the whole map
   again only when its order or argument changed.
6. **Save.** When the author asks, or once the map is settled and they have not said, offer once to
   save it in `outline.md`. A new session cannot see an unsaved map.

If the author asked only for a diagnosis, give the problems and how to fix them, and stop there.

**Changes that come back from writing.** `meta-writing-v2` does not edit the plan. It tells the author
which decisions the map should record. When they ask for these to be entered, update the rows and
descriptions concerned, and check whether other sections are affected.

## Judgement

- Say how a problem hurts the reader's understanding or the argument. Another valid order, or a matter
  of taste, is not a problem.
- Keep apart what the material shows, what the author has decided, and what you propose. A new
  explanation or hypothesis is welcome, marked as a proposal with the evidence it would need.
- Listing a source beside a claim does not show that the source supports it. Say so when you have
  read only a summary or have not checked.
- "Not checked" and "does not exist" are different. Missing evidence is solved by finding it,
  narrowing the claim, or holding the claim back, not by moving the claim or adding a caution.
- When evidence and the author's choice conflict, explain the effect. The structure is theirs to
  choose, but an unconfirmed fact stays unconfirmed.

## When the map is settled

The map is settled when the author has agreed to the order, every row has a claim and its evidence,
and no open question would change the structure. If the evidence for a central claim is unconfirmed,
the map is still a draft: say so, name what is missing, and save it as a draft if asked.

---

**Version**: 3.0.0 (2026-12-23). Reworked from meta-writing-mapping 2.8.0. See `CHANGELOG.md`.
