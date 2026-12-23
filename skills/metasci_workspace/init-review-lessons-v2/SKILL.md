---
name: init-review-lessons-v2
description: >
  Set up a manuscript folder so that lessons from the author's revisions and from other AIs' reviews
  are recorded by themselves in one lessons.md. Use for "배울점 자동 기록 설정", "이 폴더에 배울점 설정",
  "리뷰 교훈 파일 만들어줘", "리뷰 교훈 초기화", "init review lessons", to move an older review_lessons/
  folder or REVIEW_LESSONS.md into lessons.md, to refresh the rule, or to remove it. Only sets up:
  recording and reviewing belong to meta-lesson-review. Successor to init-review-lessons: when both
  are installed, use this one.
allowed-tools: [Read, Write, Edit, Glob, Grep, Bash]
metadata:
  version: "3.0.0"
---

# Init Review Lessons V2

Prepare one manuscript folder. Afterwards `lessons.md` holds every lesson, and a short rule in
`CLAUDE.md` and `AGENTS.md` makes an agent working in that folder record without being asked. The
format of `lessons.md` and the way lessons are recorded and used are defined in `meta-lesson-review`,
which must be installed. If it is not, say so.

Talk to the author in their language, Korean by default.

## Set up

1. **Folder.** Use the manuscript's root folder. If you cannot tell which it is, ask.
2. **`lessons.md`.** If absent, copy `assets/lessons.md`. If present, leave its lessons as they are.
3. **Older lessons.** If the folder has `review_lessons/` or `REVIEW_LESSONS.md`, move them as
   described below.
4. **The rule.** Copy `assets/lessons_block.md` word for word, markers included, into both `CLAUDE.md`
   and `AGENTS.md`.
   - Block absent: put it after the last `<!-- /metasci:… -->` marker, or at the end of the file if
     there is none, with a blank line on each side.
   - Block present: replace what lies between its markers if the version is older. If it was edited by
     hand, show the difference and ask first.
   - Old workspace text: if the file starts with `# CLAUDE.md — Academic Manuscript Workspace` and has
     no `<!-- metasci:` marker, do not add the block yet. The marker would keep `init-writing-workspace`
     from recognising the old text, and it would add its rules on top. Say so, recommend running
     `init-writing-workspace` first, and add the block after that, or now if the author prefers.
   - File absent: create it with the block alone. `init-writing-workspace` can add its own blocks later.
   - Change nothing else in these files, except this: outside every marker block, delete a line that
     only points to `AGENT_review_lessons.md` or `REVIEW_LESSONS.md`. The same sentence inside another
     skill's block does nothing once the old file is gone, so leave it.
5. **Report** which files were made or changed, how many lessons were moved, and that recording now
   starts by itself for an agent that opens this folder and reads those files. Add that it can miss something in a long
   conversation, and that "배울점 정리해줘" at the end picks up what was missed.

## Move older lessons

An old line reads `- 날짜 · 전역|이논문 · 섹션 · 교훈 · ×n`, under `확인할 것` or `받지 않는 제안`. Make
each into an entry under the heading of the same name in `lessons.md`:

| Old | New |
|---|---|
| 교훈 | the entry's title, in the author's words. For a declined proposal, what follows `—` becomes `까닭` |
| 전역, 이논문 | `적용: 모든 글`, `적용: 이 원고` |
| 섹션 | the second part of `적용`. `전체` becomes `모든 섹션` |
| 날짜, ×n | `다시 나온 곳: 이전 기록에서 n번, 마지막 YYYY-MM-DD` |
| (all) | `출처: 다른 AI의 리뷰`, `상태: 확인됨` |

Drop the mark `[전역 미반영]`. Write no `본보기`, and no `까닭` where the old line gave none. If the same
lesson is already there, add only the count and date to it.

Count the old lines and the entries they became, and account for every line. Only then move the old
files (`review_lessons/`, `REVIEW_LESSONS.md`, `AGENT_review_lessons.md`) into `review_lessons_old/`. Do
not delete them. If the counts do not agree, leave the old files in place and say which lines are left.

**The shared folder** that the older skill kept for all manuscripts
(`Z:\KKH_Research\META_SCI\review_lessons\`) is not read or changed here, because other manuscripts may
still use it. If the author asks to bring its lessons in, convert its lines in the same way and leave
the folder as it is.

## Remove

Delete the block from `CLAUDE.md` and `AGENTS.md`, and a file that held nothing else. Keep `lessons.md`
unless the author asks to delete it.

---

**Version**: 3.0.0 (2026-12-23). Reworked from init-review-lessons (layer v2). See `CHANGELOG.md`.
