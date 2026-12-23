# CHANGELOG — init-review-lessons-v2

## 3.0.0 (2026-12-23)

METASCI의 `init-review-lessons`(지침 v2)를 `meta-lesson-review`와 합쳐 옮겼다 (사용자 결정 "하나로 합치고
자동 기록").

- **교훈은 `lessons.md` 하나에 모은다.** 전에는 다른 AI의 리뷰에서 얻은 교훈만 `review_lessons/`에 섹션별로
  나누어 적었다. 이제 저자가 고친 것에서 얻은 배울점과 함께 적는다.
- **기록이 저절로 시작된다.** `CLAUDE.md`와 `AGENTS.md`에 짧은 규칙을 넣는다. 전에는 다른 AI의 리뷰가
  들어왔을 때만 지침을 읽었다.
- **기록하는 방법은 `meta-lesson-review`에만 둔다.** 논문 폴더마다 복사하던 `AGENT_review_lessons.md`를
  없앴다.
- **옛 기록은 옮긴 뒤 지우지 않고** `review_lessons_old/`에 보관한다.
- **공통 폴더(Z 드라이브)에는 더 쓰지 않는다.** 요청하면 그곳의 교훈을 가져오기만 한다. 새 논문으로 이어
  주는 기능은 나중에 정한다.

**시험하지 않은 것:** 실제 논문 폴더에서 실행한 적이 없다.
