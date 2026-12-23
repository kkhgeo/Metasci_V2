# Map format

How to show a map in the conversation and how to keep it in `outline.md`. Both use the same table and
the same headings.

## In the conversation

1. **Opening**, no heading, a few sentences: what you read, what one row of the map is, the core
   message (and whether it is proposed), and your conclusion.
2. **`## 한눈에 보는 구성`**: the diagram, the table, and one or two sentences on why this order.
3. **`## 단락별 설명`** (`섹션별` or `문장별` at other levels).
4. **`## 쓰지 않기로 한 것`** and **`## 다른 섹션에 요구하는 것`**, when there is something to say.
5. **`## 정해 주실 것과 확인해 주실 것`**: the questions.

Say each thing once, where it belongs. Everything the author must decide or confirm goes in part 5,
not in the descriptions.

### How to write it

Write complete sentences in plain words, and call each paragraph by its name. Earlier maps were hard
to read because they used clipped phrases, numbers, and symbols.

- Clipped: "①·③ 근거: 변화량 / 확인 필요"
- Written out: "평균 단락과 유역 평가 단락은 변화량에 기댑니다. 이 값이 표 2와 같은지 확인해 주세요."

Name a paragraph by a word found only in it: `기울기 단락`, `계절 단락`. Use the same name in the
diagram, table, and descriptions, and keep it when the order changes. Refer to a paragraph of the
draft by position ("초고의 셋째 단락"), and keep numbers the manuscript already uses ("2.1절", "그림 3").

### Diagram

One name per line, top to bottom. Beside each arrow, write why the reader moves on. For part of a
manuscript, add one line for what comes before and one for what comes after. Show a real branch or
merge if there is one. Reading order is not cause and effect.

### Table

| Column | Content |
|---|---|
| `단락` | Its name. With subsections, put a `소절` column first |
| `맡은 일` | What it does in the text, as a short phrase with a verb |
| `말하는 바` | What it tells the reader: one sentence, no stronger than the evidence |
| `근거` | The figures, tables, data, and papers it rests on, by name. Write `없음` or `확인 못 함` if that is the case |
| `상태` | `합의` if the author has agreed to it or asked for it to be written, otherwise `제안` |

In the conversation, drop `상태` while every row is a proposal. When there is a draft or an earlier map
to compare with, add a column `초고와 견주면` or `지난 지도와 견주면` with `그대로`, `고침`, `새로 넣음`,
or `자리를 옮김`. That column is not saved.

### Descriptions

Under each name, first write **what the paragraph tells the reader**: the claim of the table, then the
relations a reader would otherwise have to guess, such as what is compared with what and under which
condition. Write the content itself, not an instruction such as "차이를 논의한다". Two or three
sentences are enough for a simple paragraph.

Then, if there is something the author or the writing skill must know, add a separate paragraph that
starts with **`집필 메모:`**. It can hold why the paragraph sits here, what changed from the draft and
what the reader gains, which part is a proposal, what is missing, and what to watch for when writing.
Everything after this label stays out of the manuscript. If an interpretation is placed in Results,
note which finding it explains, how far it may go, and what is left to Discussion.

### Questions

Number them, most important first. Each is one complete question that names its paragraph, the answer
you recommend and why, and what would change with another answer.

## Example

The numbers are invented. The number of paragraphs follows from the material.

---

세 유역의 부하량 표를 읽고 논의 섹션의 구성을 잡았습니다. 지도의 한 줄은 단락 하나입니다. 핵심
메시지는 "평균이 같아도 유역마다 변화는 달랐다"로 제안합니다. 평균을 먼저 풀이하고, 그것으로 말할 수
없는 것을 구분한 뒤, 결과의 쓰임새로 맺는 세 단락을 권합니다.

## 한눈에 보는 구성

```text
(앞) 결과
    ↓
평균 단락
    ↓ 이 결과로 설명하지 못하는 부분을 구분한다
원인 단락
    ↓ 확인된 결과를 어디에 쓸 수 있는지로 이어 간다
유역 평가 단락
    ↓
(뒤) 결론
```

| 단락 | 맡은 일 | 말하는 바 | 근거 |
|---|---|---|---|
| 평균 단락 | 핵심 결과를 풀이한다 | 평균은 그대로지만 유역마다 변화는 달랐다. | 표 1 |
| 원인 단락 | 해석의 범위를 정한다 | 변화의 원인은 이 자료로 알 수 없다. | 표 1, 원인 자료는 없음 |
| 유역 평가 단락 | 결과의 쓰임새를 말한다 | 유역의 상태는 평균과 유역별 결과를 함께 보고 판단해야 한다. | 표 1 |

결과의 뜻을 먼저 말하고, 원인까지 밝혀진 것은 아니라는 선을 그은 뒤 쓰임새로 이어 가는 순서입니다.

## 단락별 설명

### 평균 단락

평균이 그대로라고 해서 유역 하나하나가 변하지 않은 것은 아니다. 평균은 두 시점 모두 40이지만 A 유역은
30만큼 늘었고 C 유역은 30만큼 줄었다. 늘어난 양과 줄어든 양이 평균에서 서로 지워졌기 때문이다.

(나머지 두 단락도 같은 방식으로 적는다.)

### 원인 단락

A 유역이 왜 늘고 C 유역이 왜 줄었는지는 변화량만으로 알 수 없다. 원인을 말하려면 그 설명에 맞는 자료가
더 있어야 한다.

집필 메모: 독자가 평균 단락을 읽고 원인까지 밝혀졌다고 받아들일 수 있어 이 자리에 두었습니다.

## 쓰지 않기로 한 것

- 강우량 증가가 원인이라는 설명. 강우 자료가 없습니다.

## 정해 주실 것과 확인해 주실 것

1. 평균 단락의 평균은 단순 산술평균입니까? 표의 값으로 계산하면 산술평균과 맞으므로 그렇게 보고 쓰기를
   권합니다. 가중평균이면 두 변화가 서로 지워진다는 설명을 다시 따져야 합니다.

---

## In outline.md

The file holds **the plan in force**, so that a reader who opens only this file is not misled. Use the
headings below, in this order, and leave out any that has nothing in it. One section with a core
message, a table, and descriptions is a complete map.

```markdown
# 원고 구성 지도

## 핵심 메시지 (YYYY-MM-DD 합의 또는 제안)

## 집필 설정 (YYYY-MM-DD)
- 자료 위치: [폴더]
- 결과에서 해석하는 범위: [답]
- 투고할 학술지: [이름 또는 미정]
- 시제와 용어: [정한 것]
- 쓰지 않을 말: [표현]

## 전체 구성
[도식, 표, 섹션별 설명]

## [섹션 이름] 섹션 (단락 수준)
본문 파일: [section_….md]
[도식, 표]
### [단락 이름]
[독자에게 전할 내용]

집필 메모: [저자와 집필 스킬만 볼 내용]
### 쓰지 않기로 한 것
### 다른 섹션에 요구하는 것

## 정해 주실 것과 확인해 주실 것

## 결정 기록
- YYYY-MM-DD [무엇을 왜 바꾸었는지 한 줄]
```

- **`집필 설정`** is shared with `meta-writing-v2`, which asks only for a line that is absent. Write a
  line only if it was settled in this conversation or found in the files. Structure often settles how
  far Results interpret, and the journal. Do not ask for the rest here. `미정` means the author said it
  is undecided, so never use it for something you did not ask.
- **`본문 파일`** names the file that holds the written text, if there is one. That file shows what is
  written and approved, so the map does not repeat it.
- **`쓰지 않기로 한 것`** lists evidence, comparisons, and explanations that were considered and
  dropped, each with its reason. The writing skill keeps them out of the text.

### Changing the file

- Read the part you will change again just before writing, because the author may have edited it.
- **Change the plan where it stands.** Replace the row, the description, and the diagram line together,
  and add one line to `결정 기록`. Do not put a new version beside the old one. Remove a question when
  it is answered, and record the answer if it changed the plan.
- Before replacing the plan of a whole section, or removing text the author wrote, copy the file to
  `outline_YYYY-MM-DD.md` beside it (add `_2` if that name is taken), and say so.
- Leave the parts outside the scope as they are. If the change makes them wrong, tell the author.
- **An older file in another shape:** keep its shape, and change only the part in hand. If it has
  several versions of one section, make clear under the heading which one is in force, and offer once
  to tidy the file. Reorganise it only if the author agrees.
