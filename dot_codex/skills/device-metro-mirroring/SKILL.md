---
name: device-metro-mirroring
description: 'aos metro' 입력, 연결된 실기기에서 개발 앱을 Metro에 연결하거나 화면 미러링을 준비해 달라는 요청, 또는 UI를 실기기에서 확인하는 작업에 사용한다. Crushpop·Offblank 대상 범위와 확인 화면 캡처 공유 규칙을 담는다.
---

# 실기기 Metro 연결과 미러링

- 서비스 이름 없이 연결된 실기기의 Metro 연결과 미러링을 요청하면 Crushpop과 Offblank 두 서비스 모두를 대상으로 한다. 특정 서비스를 명시한 경우에는 그 범위를 따른다.
- 요청한 각 실기기에서 두 서비스의 개발 앱을 각각 서비스에 맞는 Metro에 연결하고, 기기별 미러링을 준비한다.
- UI를 실기기에서 확인할 때는 확인한 화면을 미러링으로 캡처해 작업 결과와 함께 채팅에 보여준다. 수정 전후를 실기기에서 확인했다면 두 화면을 함께 보여준다.

## aos metro

- `aos metro`라고 입력하면 `adb devices -l`에서 현재 연결된 Android 실기기를 확인하고, 이 프로젝트에서 실행 중인 기존 Metro를 모두 종료한 뒤 현재 체크아웃에서 새로 시작한다.
- 기존 기기 배치를 확인해 재사용한다. 한 서비스만 실행할 때는 Metro 기본 포트인 `8081`을 사용한다. 두 서비스를 동시에 실행할 때는 Offblank에 `8081`을 사용하고 Crushpop은 기존의 별도 포트를 재사용한다.
- Crushpop은 `pnpm start:dev`, Offblank는 `pnpm start:offblank`에 `--dev-client --localhost --port <포트>`를 붙여 실행한다.
- Metro의 `/status` 응답을 확인하고, 각 실기기에 서비스 포트를 `adb -s <기기> reverse`로 연결한다. 기기별 개발 앱을 새 Metro URL로 열고 연결 결과를 확인한다.
