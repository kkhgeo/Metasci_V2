---
name: init-workspace-v2
description: >
  Set up any research project folder (manuscript, data analysis, code, or a mix) with working rules the
  author can edit for that study: rules.md, lessons.md, and a short pointer in CLAUDE.md and AGENTS.md.
  Use for "작업 폴더 설정", "이 폴더 초기화", "연구 원칙 설치", "대화 규칙 설정", "대화 설정 바꿔줘",
  "이 연구에 맞게 규칙 바꿔줘", "지난 폴더 설정 가져와", "배울점 자동 기록 설정", "init workspace", to upgrade
  a folder set up by the older init skills, or to remove the setup. Not for figure specifications
  (init-figure-rules), and not for recording or reviewing lessons (meta-lesson-review). Replaces
  init-research-principles, init-writing-workspace, init-communication-rules, and init-review-lessons:
  when they are installed too, use this one.
allowed-tools: [Read, Write, Edit, Glob, Grep, Bash]
metadata:
  version: "3.1.0"
---

# Init Workspace V2

Prepare one project folder. Everything lives in that folder, so each study can have its own rules. This skill
settles how the AI works and talks there. How to review a manuscript, how a section is built, and where
results go belong to the skills that do that work and to `outline.md`: do not put them in `rules.md` unless the
author asks.

| File | Holds | Who changes it |
|---|---|---|
| `rules.md` | what is particular to this study, how to talk, how to work, whether lessons are recorded | the author, by hand or by asking |
| `lessons.md` | lessons from the author's corrections | `meta-lesson-review` |
| `CLAUDE.md`, `AGENTS.md` | a short block that points to `rules.md` | this skill only, inside its markers |

The rules stand in one file, so that a change is made once and holds for Claude Code and Codex alike.
Talk to the author in their language, Korean by default.

## Set up

1. **Folder.** Use the project's root folder. If you cannot tell which it is, ask. Look at what it
   holds, including any `CLAUDE.md`, `AGENTS.md`, `rules.md`, and files from the older init skills.
   - `rules.md` and the block are both there: it is already set up. Go to **Change** or **Upgrade**.
   - A `rules.md` without the block belongs to someone else until shown otherwise. Do not overwrite it.
     Show it and ask.
   - Files from the older skills: do **Upgrade** along with the steps below.
2. **Ask once**, in one message, with your proposal already filled in, so that "좋아" is enough:
   - how the AI should talk: show the four choices under **Conversation choices**, and nothing about the
     single settings behind them.
   - anything particular to this study that you should know. They may leave it for later.
   - whether to start from an earlier project folder. If so, see **Start from another folder**.

   If the author has already said something, do not ask it again. If they say to use the defaults, go on.
3. **`rules.md`.** Copy `assets/rules.md`, then:
   - enter the answers. Keep the choices in parentheses, so that the author sees what else is possible.
   - under `이 연구의 특성`, write only what the author said or the files plainly show. The rest stays
     `미정`.
4. **`lessons.md`.** If absent, copy `assets/lessons.md`. If present, leave it as it is.
5. **The pointer.** Put `assets/pointer_block.md`, word for word and markers included, at the top of both
   `CLAUDE.md` and `AGENTS.md`. Create a missing file with the block alone. Change nothing else in them.
6. **Report** the files made or changed, the settings in force, and that `rules.md` can be edited at any
   time by hand or by asking. Say that a new conversation reads it from the start, and that
   automatic recording can miss something in a long one, which "배울점 정리해줘" picks up.

## Conversation choices

Show this as it stands, in the author's language. They answer with one number.

> AI가 어떻게 답하면 좋을까요?
>
> 1. **보통** (기본): 결론과 필요한 까닭을 담백하게
> 2. **짧게**: 결론만
> 3. **자세히**: 근거와 과정까지, 전문용어를 풀어서
> 4. **규칙 없이**: AI가 평소대로
>
> 1, 2, 3은 모두 항공 정비 매뉴얼처럼 한 문장에 한 가지만, 조건을 먼저 씁니다.
> 번호 하나만 적어 주세요. 그냥 "좋아"라고 하시면 1번입니다.

Write the number and its name on the line `답변 방식`. `rules.md` holds the concrete rules of choices 1 to 3
and the common ones, which 4 leaves unused; keep them all, so that a later change is one number. If an older `rules.md` has `길이`
and `말투` instead, offer to replace those two lines with `답변 방식` and its rules, keeping what the author
wrote.

## Start from another folder

The author names the earlier folder. From its `rules.md`, copy everything except `이 연구의 특성`. From its
`lessons.md`, copy only the entries whose `적용` says `모든 연구`, without their `다시 나온 곳` lines. Leave the earlier folder
unchanged. Show the author which settings and how many lessons came over, since this study may need others.

## Change

When the author wants to change how the AI talks without saying what, show the four choices again. If they
name one thing ("영어로 답해줘", "묻지 말고 고쳐"), change only that line of `대화 설정`.

When the author asks for a different rule or setting, change that line of `rules.md` and nothing else, show
it before and after, and follow it from then on. If a request made in passing sounds like a lasting
preference, ask whether to put it in the file. If they want it in other folders too, change those they name.

`rules.md` belongs to the author. Never replace it with the asset. If the asset has gained a rule the file
lacks, offer that rule, and add it only if they agree.

## Upgrade a folder from the older skills

First copy `CLAUDE.md` and `AGENTS.md` into `old_rules/`. If that folder exists, use `old_rules_2/` and so on.

1. **Old rules.** In both files, these are replaced by `rules.md` and the pointer:
   - the blocks `metasci:research-principles`, `metasci:writing-workspace`, `metasci:communication-rules`,
     and `metasci:lessons`, markers included;
   - the text without markers that starts with `# CLAUDE.md — Academic Manuscript Workspace`, up to
     `## Project-Specific` or the end of the text that skill wrote;
   - outside the blocks, a line that only points to `AGENT_communication.md`, `AGENT_review_lessons.md`,
     or `REVIEW_LESSONS.md`.

   Before removing them, find what the author added or changed. `references/older_rules/` holds the text those
   skills installed, one file per version. Compare the old text with the version that differs least, by
   `diff`, not by eye. Put the author's own lines in `rules.md` where they belong and show them; if one
   contradicts a lesson or another rule, ask which holds. Do not carry over an unchanged old rule:
   `rules.md` replaces it. Text outside the blocks, such as `## Project-Specific`, stays where it is.
   Lines that stand in only one of the two files are the author's too.
2. **`AGENT_communication.md`.** Move it into the same `old_rules/` folder once its additions are handled in
   the same way.
3. **Older lessons**, in `review_lessons/` or `REVIEW_LESSONS.md`. An old line reads
   `- 날짜 · 전역|이논문 · 섹션 · 교훈 · ×n`, under `확인할 것` or `받지 않는 제안`. Make each into an entry
   under the heading of the same name in `lessons.md`:

   | Old | New |
   |---|---|
   | 교훈 | the entry's title, in the author's words. For a declined proposal, what follows `—` becomes `까닭` |
   | 전역, 이논문 | `적용: 모든 연구`, `적용: 이 연구` |
   | 섹션 | the second part of `적용`. `전체` becomes `모든 섹션` |
   | 날짜, ×n | `다시 나온 곳: 이전 기록에서 n번, 마지막 YYYY-MM-DD` |
   | (all) | `분야: 글쓰기`, `출처: 다른 AI의 리뷰`, `상태: 확인됨` |

   Drop the mark `[전역 미반영]`. Write no `본보기`, and no `까닭` where the old line gave none. If the same
   lesson is already there, add only the count and date to it. Count the old lines and the entries they
   became, and account for every line. Only then move `review_lessons/`, `REVIEW_LESSONS.md`, and
   `AGENT_review_lessons.md` into `review_lessons_old/`. If the counts do not agree, leave them in place and
   say which lines are left.

Delete none of the old files. Leave `AGENT_figures.md`, `figure_spec.yaml`, and `figspec.py` alone. If
`AGENT_figures.md` is there, add to `일하는 원칙`: `그림 작업 전에 AGENT_figures.md를 읽는다.` The old blocks held
that pointer.

The older skill also kept lessons for all manuscripts in a shared folder
(`Z:\KKH_Research\META_SCI\review_lessons\`). Other manuscripts may still use it, so do not change it. If
the author asks for its lessons, convert its lines in the same way.

## Remove

Delete the pointer block from `CLAUDE.md` and `AGENTS.md`, and a file that held nothing else. Keep
`rules.md` and `lessons.md` unless the author asks to delete them.

---

**Version**: 3.1.0 (2026-12-29). See `CHANGELOG.md`.
