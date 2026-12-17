# intent-interview

[English](README.md) · 한국어

에이전트가 무언가를 만들기 전에, 내가 진짜 원하는 것을 객관식 한 문항씩 찾아내는 에이전트 스킬입니다.

- **한 번에 한 문항만 묻습니다.** 답이 나머지를 가장 많이 바꾸는 문항부터 묻습니다.
- **선택지는 기능 이름이 아니라 장면입니다.** 기획서를 쓰는 대신 그림 하나를 고르면 됩니다.
- **원하는 것을 묻는 문항에는 추천 답이 없습니다.** 추천은 답을 끌어당겨 진짜 의도를 가립니다.
- **스스로 멈춥니다.** 다음 세 문항의 답을 맞힐 수 있게 되면, 결과를 내 말 그대로 되읽고 확인받습니다.

## 이렇게 묻습니다

> "영업팀 대시보드"를 요청하셨습니다. 어느 아침에 가까운가요?
>
> 1. 팀장이 오전 9시에 열어서 팔로업이 밀린 사람을 봅니다.
> 2. 영업 담당자가 각자 열어서 자기 다음 통화 다섯 건을 봅니다.
> 3. 경영진이 금요일에 열어서 분기 흐름을 봅니다.

추천 표시는 없습니다. 1 대신 2를 고르면 쓰는 사람, 필요한 데이터, "끝났다"의 기준이 모두 달라집니다.

## 설치

Claude Code:

```
/plugin marketplace add robfold/intent-interview
/plugin install intent-interview@intent-interview
```

다른 에이전트는 [skills CLI](https://skills.sh)로 설치합니다.

```
npx skills add robfold/intent-interview
```

또는 [`skills/intent-interview/`](skills/intent-interview/) 폴더를 에이전트의 스킬 폴더에 복사합니다. Claude Code는 `~/.claude/skills/`입니다.

## 쓰는 법

에이전트에게 "만들기 전에 나부터 인터뷰해"라고 하거나 스킬 이름으로 부릅니다. 하네스에 구조화된 질문 도구가 있으면 그것을 씁니다(Claude Code는 `AskUserQuestion`). 없으면 채팅에 번호 선택지를 보입니다.

## 마지막 확인

에이전트가 결과, 이유, 성공 기준, 제약, 제외할 일을 한 줄씩 보여 줍니다. 요약을 읽고 네 가지 중 하나를 고릅니다.

1. 이대로 확정
2. 결과나 이유 수정
3. 성공 기준 수정
4. 제약이나 제외할 일 수정

4번만 고르면 둘 중 어느 쪽을 고칠지 묻습니다. “매출 예측도 빼 줘”라고 바로 말하면 그 내용을 반영해 다섯 줄을 다시 보여 줍니다. “응, 그런데…”처럼 수정이 붙은 답은 다시 확인합니다.

확정하면 사용자의 답, 에이전트의 판단, 미정인 일을 구분해 기록합니다. 저장할 곳을 정하지 않았다면 대화에만 남깁니다. 구현·배포·발신에는 별도 승인이 필요합니다.

## 대화 예시와 테스트

Claude Code에 가상의 사용자 답변을 입력한 기록입니다.

- [영업팀 화면](examples/sales.ko.md)에서 개인별 순위에 이어 매출 예측도 제외한 뒤 확정합니다.
- [도서관 목록](examples/library.ko.md)에서 이유와 제약을 고치고 확정 전에 중단합니다.

Python 3으로 `python3 -B -m unittest discover -s tests -v`를 실행합니다. CI는 플러그인 구성, 질문 규칙, 위 두 대화 기록을 검사합니다. 모델을 호출하지 않습니다.

Claude Code에 로그인한 상태에서 `python3 -B tests/live.py`를 실행하면 실제 모델로 도서관 사례를 시험합니다. 성공 기준을 ‘5분 안에 확인’으로 바꾼 뒤 새 요약과 최종 기록을 검사합니다. 이 명령은 Claude 사용량을 소모합니다.

<details>
<summary>이전 버전의 영업 대시보드 시연</summary>

![Claude Code에서 영업 대시보드에 관해 일곱 번 묻고 결과를 파일에 기록하는 장면](assets/demo.gif)

이전 버전의 확인 선택지는 지금과 다릅니다. [당시 생성한 INTENT.md](examples/sales-dashboard/INTENT.md)를 함께 볼 수 있습니다.

</details>

## 다른 스킬이 맞을 때

이미 계획이 있고 그 빈틈을 찾고 싶다면 [Matt Pocock의 `grill-me`](https://github.com/mattpocock/skills)를 쓰세요. 한 라운드에 열린 질문 여러 개를 추천 답과 함께 냅니다. 클릭하는 객관식은 [일부러 범위 밖에 두었습니다](https://github.com/mattpocock/skills/blob/main/.out-of-scope/native-question-tool.md).

`intent-interview`는 그 앞 단계에 씁니다. 요청이 아직 흐리고, 글로 쓰기보다 고르는 쪽이 편할 때입니다.

## 출처

[addyosmani의 `interview-me`](https://github.com/addyosmani/agent-skills/tree/main/skills/interview-me), [mattpocock의 `grilling`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling), [devbrother2024의 `deep-interview`](https://github.com/devbrother2024/skills/tree/main/deep-interview)의 아이디어 위에 만들었습니다. 문장은 새로 썼습니다. 무엇을 어디서 가져왔는지는 [SKILL.md](skills/intent-interview/SKILL.md) 끝에 있습니다.

## 라이선스

[MIT](LICENSE)
