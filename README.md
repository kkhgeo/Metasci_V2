# Metasci_V2

[METASCI](https://github.com/kkhgeo/METASCI)의 스킬을 하나씩 점검해서 옮겨 담는 저장소입니다.
점검을 마친 스킬만 넣습니다.

## 들어 있는 스킬

| 스킬 | 하는 일 | 옮겨 온 판 |
|---|---|---|
| `meta-writing-mapping-v2` | 원고의 구성(단락의 역할, 순서, 근거)을 정해 `outline.md`에 남긴다 | METASCI `meta-writing-mapping` 2.8.0 |
| `meta-writing-v2` | 그림, 표, 데이터와 선행 문헌으로 논문 섹션의 초안을 쓴다 | METASCI `meta-writing` 1.13.0 |
| `meta-review-v2` | 초고의 논증이 서는지, 문장이 분명한지 점검한다. 참조 논문은 없어도 된다 | METASCI `meta-review` 3.1.0 |
| `extraction-style-v2` | 참조 논문 PDF에서 구조, 문장 틀, 단어와 구, 문체를 뽑아 코퍼스로 정리한다 | METASCI `extraction-style` 3.1.0 |
| `extraction-style-synthesis-v2` | 추출한 논문 3편 이상을 함께 세어 섹션별 문체 프로필을 만든다 | METASCI `extraction-style-synthesis` 1.0.0 |
| `meta-styling-v2` | 초고의 구조와 표현을 참조 논문의 문체에 맞춘다. 내용이 그대로인지 확인한다 | METASCI `meta-styling` 5.2.1 |
| `extraction-knowledge-v2` | 논문 PDF에서 그 논문의 발견과 인용한 지식을 원문 문장, 쪽수와 함께 뽑는다 | METASCI `extraction-knowledge` |
| `meta-lesson-review` | 글, 분석, 그림, 코드를 저자가 바로잡을 때 배울점을 `lessons.md`에 기록하고, 검토를 요청하면 그 배울점에 어긋나는 곳만 찾는다. 글은 쓰지 않는다 | 새로 만듦 |
| `init-workspace-v2` | 연구 폴더에 고쳐 쓸 수 있는 작업 규칙(`rules.md`)과 `lessons.md`를 넣는다. 옛 init 스킬로 만든 폴더를 옮긴다 | METASCI `init-research-principles`, `init-writing-workspace`, `init-communication-rules`, `init-review-lessons` |

옮겨 온 스킬은 이름에 `v2`가 붙어 있어 옛 스킬과 나란히 설치할 수 있습니다.

## 설치

Git과 Node.js가 필요합니다.

```
git clone https://github.com/kkhgeo/Metasci_V2 ~/.metasci/Metasci_V2
node ~/.metasci/Metasci_V2/tools/install-skills.mjs --apply
```

Claude Code에는 `~/.claude/skills/`, Codex에는 `~/.codex/skills/`에 링크를 만듭니다. `--apply`를 빼면
무엇을 할지 보여주기만 합니다. 링크이므로 갱신은 `git pull`이면 됩니다. Windows에서는 개발자 모드나
관리자 권한이 필요합니다.

링크를 쓰지 않으려면 `skills/` 아래 세 묶음(`metasci_writing`, `metasci_extraction`, `metasci_workspace`) 안의 스킬 폴더를 통째로 `~/.claude/skills/`에
복사합니다. claude.ai에서 쓰려면 같은 폴더를 zip으로 묶어 스킬로 올립니다.

`extraction-style-v2`와 `extraction-knowledge-v2`는 Python 3와 PDF 추출 프로그램이 필요합니다: `pip install pypdfium2`

## 고칠 때

`skills/`만 손으로 고칩니다. `codex-skills/`는 여기서 만들어집니다.

```
node tools/build-agent-skills.mjs           codex-skills/ 다시 만들기
node tools/build-agent-skills.mjs --check   만든 것이 최신인지 확인
```
