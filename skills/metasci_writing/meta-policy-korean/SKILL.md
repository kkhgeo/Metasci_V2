---
name: meta-policy-korean
description: |
  Writes Korean policy text (institute reports, policy briefs, policy papers) from an outline.md (맵핑), a
  topic, or a draft to develop, then improves it over several passes that add what the reader needs and
  cut what they do not. Use for "정책 보고서 써줘", "이 주제로 정책 보고서 써줘", "맵핑대로 정책 보고서 써줘",
  "개선방안 절 써줘", "정책 제언 써줘", "정책 브리프 써줘", "정책 논문 써줘", "이 정책 단락 발전시켜줘", "반복해서
  다듬어줘" on policy text, or "write a Korean policy report". Not for scientific papers in Korean
  (meta-writing-korean), sentence proofreading alone (meta-clarity-korean), or English manuscripts
  (meta-writing-v2).
allowed-tools: [Read, Write, Edit, Glob, Grep, WebSearch, WebFetch]
---

# Meta-Policy-Korean

A scientific paper is judged on whether its answer holds. A policy text is also used to decide something.
Its reader wants to know what is wrong, what should be done and by whom, on what grounds, and how sure that
is. Write what this reader needs, in the order that convinces them, and stop there.

How to say it is left to you. Good policy prose in Korean reads as one line of argument, in the plain `-다`
style, not as a list of requirements that have been met. If the author's own writing or an institution's
format is at hand, follow it.

## Start

- **From an `outline.md`:** it is the plan. Write one paragraph at a time from it, without what stands after
  `집필 메모:` or under `쓰지 않기로 한 것`.
- **From a topic:** narrow it to one question that someone has to decide, and find out what the evidence
  can support. Show the author the question, the main findings, the recommendations they would carry, and the
  order. For a whole report, wait for their answer. For one section, go on with what you recommend.
- **From a draft:** keep its claim. Go straight to the passes.

Say in one line what the piece tells its reader. Everything below is measured against that line.

## What must not go wrong

A policy text can be acted on, so a wrong fact does more harm than a missing one.

- Take figures, statutes, dates, and the body in charge only from the author's material or a source you have
  opened. Laws and ministries change, so check what is in force. Mark what you cannot find as `[확인: …]`.
- Recommend only as strongly as the evidence allows. Let the reader see what is known, what you conclude
  from it, and what is proposed. Ordinary sentences can do this.
- If a source speaks against the claim, the text has to deal with it. Telling the author is not enough.

## Passes

A first draft shows what the text says. Only then can you see what it lacks and what it does not need. So
draft, then go through it again, each time from the text as it now stands and with a different question:

1. **The argument.** Read as the person who has to decide, and one who doubts it. Where would they ask
   "그래서?", "왜?", or "이미 있지 않은가?" Add the answer. Cut what does not help the line above, even if it is
   correct and took work to find.
2. **The evidence.** Go back to the sources. Is each statement there, as strongly as it is put? Look for what
   would weaken the claim, and either answer it or narrow the claim.
3. **The reading.** Read it through once without stopping. Join, reorder, shorten. Take out what is said
   twice and anything that sounds like a checklist.

Before changing the text in a pass, write down what you will add and cut, and why, in a line each. "더
명확하게" is not a reason. "이미 관측연보가 있는데 무엇이 없다는 것인지 묻게 된다" is.

An addition has to answer a question the reader would really ask, and has to come from the material. When you
add, look for something that can now go. Text that only grows is a sign that the passes are collecting, not
improving.

After the third pass, compare the result with the version before it. If a change in one pass undid another,
or the argument moved, go round once more. Otherwise stop. The first passes bring most of the gain, and later
ones tend to wear down good sentences. If an earlier version reads better, return to it.

For a whole section, make the first pass on the section and its paragraph order, and the others paragraph by
paragraph. If the author wants to steer, stop after each pass and show it.

## Hand over

Give the text first. Then, briefly:

- **바뀐 과정:** for each pass, what was added and what was cut, with the reason. Skip a pass that changed
  nothing.
- **자료:** what you used, and what you read only in summary.
- **여쭐 것:** only questions whose answer would change what the text says. Settle spelling of names, citation
  style, and the like by a sensible default, once for the whole manuscript, and mention it in one line.

Keep the first draft in case the author prefers something in it. Save to their file when they accept.

---

**Version**: 2.0.0 (2026-12-31). See `CHANGELOG.md`.
