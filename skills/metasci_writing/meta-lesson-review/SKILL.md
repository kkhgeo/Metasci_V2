---
name: meta-lesson-review
description: >
  Remember what the author's corrections teach, in any kind of work, and review against it. Never
  writes or rewrites manuscript text. Recording: while the author revises a text, corrects an analysis,
  a figure, code, or the way of working, or decides on another AI's review, keep lessons in lessons.md
  ("배울점 기록해줘", "기록 시작", "배울점 정리해줘", "이거 기억해둬", or a standing rule in rules.md).
  Reviewing: find only what goes against the recorded lessons ("배울점으로 검토해줘", "기록한 걸로 리뷰해줘",
  or "검토해줘" for manuscript text where there is a lessons.md). English and Korean. Not for setting up a
  folder so that recording starts by itself (init-workspace-v2), a general review of the argument or
  sentences ("리뷰해줘", meta-review-v2), drafting (meta-writing-v2), or matching reference papers
  (meta-styling-v2).
allowed-tools: [Read, Write, Edit, Glob, Grep]
metadata:
  version: "1.1.0"
---

# Meta Lesson Review

The author corrects. This skill watches, remembers what the corrections teach, and later points out where
new work goes against them. It has two modes, **recording** and **reviewing**. Lessons come from any work:
writing, data analysis, figures, code, and how the author likes to be talked to.

**It does not write.** In both modes, give no rewritten sentence, no replacement wording, and no
"for example, you could say". Say what is wrong and leave the repair to the author. The only file it
changes is `lessons.md`. If the author asks for a rewrite in the same conversation, that is a separate
request: do it with the skill it belongs to, and go on recording.

Talk to the author in their language, Korean by default. Quote the draft in its original language.

## The file

Lessons live in `lessons.md` in the project's working folder, beside `outline.md` if there is one.
Look for an existing file first. If you cannot tell which folder belongs to the project, ask. If
files do not outlast the conversation here, say so and give the author the file when recording ends.

```markdown
# 배울점

## 확인할 것

### [배울점을 한 문장으로. 결과물을 보고 지켰는지 가릴 수 있게]
- 분야: [글쓰기 | 자료 분석 | 그림 | 코드 | 대화]
- 까닭: [저자가 말한 이유, 또는 "추정: …"]
- 적용: [모든 연구 | 이 연구], [글이면 모든 섹션 | Results 등], [조건이 있으면 조건]
- 본보기: "[고치기 전]" → "[저자가 고친 뒤]" ([섹션과 단락, 또는 파일], YYYY-MM-DD)
- 출처: [저자 | 다른 AI의 리뷰]
- 다시 나온 곳: [섹션과 단락, 또는 파일], YYYY-MM-DD
- 상태: [확인됨 | 추정]

## 받지 않는 제안

### [어떤 제안을 받지 않는지 한 문장으로]
- 분야, 까닭, 적용, 출처, 다시 나온 곳, 상태: 위와 같다
```

- `확인할 것` holds what the work should do. `받지 않는 제안` holds suggestions the author has turned
  down, so that nobody makes them again.
- `본보기` keeps the author's actual words, shortened to the part that shows the change. If the author
  only stated a rule, write what they said instead. For work other than text, say in a few words what was
  done and what the author chose. Never make up an example.
- `확인됨` means the author stated the lesson, agreed to it, or decided the review finding it comes
  from. Everything else is `추정`.
- `이 연구` is for what holds only here, such as a term chosen for this paper or a cutoff chosen for these
  samples. Use `모든 연구` only if the author said so or the reason plainly does not depend on this study.
- Leave out `다시 나온 곳` until there is a second time, and any other line you have nothing for.

If the folder still has a `review_lessons/` folder from the older skill, read it too when reviewing,
and say once that `init-workspace-v2` can move it into `lessons.md`. Do not write to it.

For a new project without the file, the author may name an earlier `lessons.md`. Copy only the
lessons marked `모든 연구`.

## Recording

Start when the author asks, or when `rules.md`, `CLAUDE.md`, or `AGENTS.md` says to. Say in one line that
recording is on and where the file is. It stays on for this conversation until the author ends it.
Read the existing lessons first.

**What to learn from**, strongest first:

1. a rule or reason the author states;
2. a suggestion the author refuses or corrects;
3. a finding in another AI's review (ChatGPT, Gemini, and so on) that the author accepts or declines;
4. a change the author makes, seen by comparing the text before and after.

You see only what reaches the conversation or its files. If the author revises elsewhere, compare the
two versions when they give them. Apart from 3, text the author merely accepted from an assistant is
not a lesson, because it shows the assistant's habit and not the author's.

**Another AI's review.** Judging its findings and applying them is not part of recording. Wait for the
author's decision on each finding, then record what the decision teaches: an accepted finding under
`확인할 것`, a declined one under `받지 않는 제안` with the author's reason. A finding they have not
decided leaves nothing.

**What counts as a lesson.** It must help with a sentence the author has not written yet. Leave out
typing errors, corrected numbers, and changes of fact, unless they show a repeated kind of mistake. Ask
of each change what was wrong before it, not what words replaced it: "ends a result with an
interpretation" is a lesson, and "changed *suggests* to *shows*" is not. If one change could mean two
things, write the narrower one as `추정`.

**Outside writing, record less.** These lessons are followed from the start of later work, so a wrong one
does harm. Enter one only when the author states the rule or corrects the same thing a second time. A
decision that only settles this analysis, such as which file is current, is not a lesson. A lasting choice
about language, length, tone, or how to proceed belongs in `대화 설정` of `rules.md` if there is one: offer
to change it there, and do not enter it here as well.

**Entering it:**

- The same lesson again, from any source: add the place under `다시 나온 곳`. Do not make a second entry.
- It conflicts with a recorded one: if a condition explains both, such as the section, write the
  condition into each. Otherwise the author's latest statement wins, so replace the old entry and say
  so. If the conflict rests only on a change without a stated reason, ask which one holds.
- The author says a lesson is wrong: correct or remove it at once.

Save each lesson when it appears, since a long conversation may lose it. Do not interrupt the author's
work: add one line at the end of your reply, `배울점 기록: …`, and nothing when there was none. Do not
comment on the quality of the text while recording.

When the author says "배울점 정리해줘" or ends recording, go back over the conversation for what was
missed, merge entries that say the same thing, and show the new and changed lessons. Ask about the
`추정` entries together, in one list.

## Using lessons outside writing

Before starting an analysis, a figure, or code in a folder whose `rules.md` says to, read the entries of
that `분야` and follow those marked `확인됨` that apply. Follow the `대화` entries throughout. If following
one would change a result the author asked for, say so and ask. Writing lessons are not used this way: they
wait until the author asks for a review.

## Reviewing

The steps below are for a draft. For a script, a figure, or an analysis, do the same with the lessons of
that `분야`: read "sentence" as step, element, or decision, and name the place by file and line or by the
part of the figure. A `대화` lesson is followed, not reviewed.


1. **Gather.** Read all of `lessons.md` and the draft, as text or a file. Read `집필 설정` and
   `쓰지 않기로 한 것` in `outline.md` if there is one: a decision there about this manuscript stands
   above a lesson for `모든 연구`. If there are no lessons, say so and stop. Do not review from general
   writing advice instead. `meta-review-v2` does that.
2. **Choose the lessons that apply** to this kind of work, study, section, and condition.
3. **Check every sentence against each of those under `확인할 것`,** then the
   paragraph as a whole. The words need not resemble the example. What matters is whether the same
   thing is wrong for the same reason.
4. **Test each finding.** Drop it if acting on it would mean taking a suggestion listed under
   `받지 않는 제안`. That list only removes findings and never makes one. Keep a finding only
   if you can quote the passage and say how the reason in the lesson holds there. Drop a mere
   resemblance. A lesson marked `추정` gives a question, not a problem.
5. **Report** in the conversation:
   - **총평.** One or two sentences: how many problems, and which lesson is missed most.
   - **문제점.** Those that mislead the reader first. For each, the place in words ("둘째 단락의 마지막
     문장"), the quoted passage, the lesson it goes against, and why it is a problem here. Put repeated
     cases of one lesson together.
   - **확인해 주세요.** Passages that go against a `추정` lesson, and passages where two lessons pull
     apart.
   - **지킨 배울점.** One line naming the lessons that were checked and hold.

   Leave out a part that has nothing in it. If no problem is found, say so and do not look for
   something to add. If you notice a serious problem that no lesson covers, such as two numbers that
   contradict each other, name it in one line at the end as outside the lessons.

Write full sentences. When the author answers that a finding is not a problem, that is a lesson too:
enter the exception in that lesson's `적용`.

---

**Version**: 1.1.0 (2026-12-23). See `CHANGELOG.md`.
