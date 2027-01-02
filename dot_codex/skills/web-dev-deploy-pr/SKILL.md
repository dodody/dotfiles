---
name: web-dev-deploy-pr
description: 사용자가 "dev deploy"라고 입력하거나, crushpop-chatbot-web의 웹 dev 배포나 development → dev-deploy PR 생성을 요청받았을 때 사용한다. PR 생성까지만 하고 merge하지 않는다. 배포 범위 커밋 확인, 중복 PR 확인, `YYYY-MM-DD FE Dev 배포` 제목과 커밋 목록 본문 규칙을 담는다.
---

# 웹 dev 배포 PR

- 사용자가 "dev deploy"라고 입력하면 아래 규칙으로 PR을 확인 없이 바로 만들고 PR URL·제목·포함 커밋 수를 보고한다. merge는 하지 않는다. 같은 head·base로 열린 PR이 있으면 새로 만들지 않고 그 PR을 알린다. 배포할 커밋이 없으면 PR을 만들지 않고 알린다.
- `crushpop-chatbot-web`의 웹 dev 배포는 작업 브랜치 → `development` PR 머지 후, `development` → `dev-deploy` PR을 만드는 흐름으로 진행한다. `dev-deploy` PR이 머지되면 개발 도메인에 배포된다.
- `origin/dev-deploy..origin/development` 범위의 비병합 커밋을 확인하고, 이미 열린 `dev-deploy` 대상 PR이 있는지 먼저 확인한다.
- 제목은 `YYYY-MM-DD FE Dev 배포` 형식(작업 당일 날짜)으로 작성한다.
- 본문은 아래 형식으로 해당 범위의 커밋 제목을 오래된 순으로 나열한다. 커밋 제목을 임의로 수정하거나 요약하지 않는다. `create-pr` 스킬의 상세 본문 섹션은 쓰지 않는다.

  ```markdown
  # 변경사항

  - <커밋 메시지 1>
  - <커밋 메시지 2>
  ```

- `create-pr` 스킬의 `development` PR 생성 전 오류 확인 규칙은 `dev-deploy` PR에 적용하지 않는다.
- 배포 대상 작업 PR이 아직 `development`에 머지되지 않았다면 PR 생성 전에 사용자에게 알린다.
