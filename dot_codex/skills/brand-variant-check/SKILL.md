---
name: brand-variant-check
description: 같은 화면이 crushpop과 offblank에서 각각 어떻게 보이는지 비교·검증하라는 요청에 사용한다("두 브랜드로 비교", "offblank에서는 어떻게 나와", "다크모드 색 분리 확인"). 연결된 Android 기기 두 대에 브랜드를 하나씩 띄워 같은 화면을 동시에 캡처하고 나란히 비교한다.
---

# 두 브랜드 화면 비교 (Android 기기 2대)

## 준비

- `adb devices -l`로 연결된 기기를 확인한다. 보통 두 대가 연결되어 있다.
- 기기마다 브랜드를 하나씩 맡긴다. 사용자가 지정하지 않으면 첫 번째 기기 = crushpop, 두 번째 기기 = offblank로 정하고 어느 기기가 어느 브랜드인지 알린다.
- 앱 패키지와 scheme은 `crushpop-chatbot-rn/config/services.json`이 기준이다. 개발 앱은 crushpop `com.thecrispy.crushpop.dev`(`crushpop-dev`), offblank `com.offblank.ai.dev`(`offblank-dev`)다.
- 맡은 기기에 해당 개발 앱이 없으면 그때 설치한다. 실행·설치·Metro 연결은 `device-metro-mirroring` 스킬과 `pnpm android:dev` / `pnpm android:offblank:device` 등 `package.json` 스크립트를 따른다.

## 같은 화면 띄우기

- 화면 경로를 딥링크로 열 수 있으면 두 기기에 같은 경로를 연다.
  `adb -s <serial> shell am start -a android.intent.action.VIEW -d "<scheme>://<경로>" <패키지>`
  - 경로는 앱 코드의 딥링크·라우트 처리에서 확인하고 추측하지 않는다.
- 딥링크로 갈 수 없는 화면은 사용자에게 두 기기에서 그 화면을 열어 달라고 하고, 열었다고 하면 캡처한다.

## 캡처와 비교

```bash
python3 ~/.codex/skills/brand-variant-check/scripts/capture_pair.py \
  --out <스크래치 폴더> --name <화면-조건> \
  --left <crushpop 기기 serial>:crushpop --right <offblank 기기 serial>:offblank
```

- 캡처 전에 `adb -s <serial> shell dumpsys power | grep mWakefulness`로 화면이 켜져 있는지 확인한다. `Awake`가 아니면 `adb -s <serial> shell input keyevent KEYCODE_WAKEUP`으로 깨우고, 잠금 화면이면 사용자에게 잠금 해제를 요청한다. 꺼진 화면은 검은 이미지로 찍힌다.
- 두 기기를 동시에 캡처하고 `<이름>-compare.png`로 나란히 붙인다. 비교 이미지를 채팅에 보여준다.
- 다크모드 비교가 필요하면 두 기기에 `adb -s <serial> shell cmd uimode night yes`로 전환해 다시 찍고, 끝나면 원래 값(`night no` 등 확인한 처음 상태)으로 되돌린다.

## 국가 바꿔서 비교하기

- 국가는 기기 설정이 아니라 로그인된 테스트 계정의 가입 국가(`crushpop.user_profiles.country_code`)를 dev DB에서 바꿔 맞춘다.
- 접속 주소는 `~/.config/crushpop/dev-db.env`의 `DEV_POSTGRES_URL`에 있다. 주소·비밀번호를 SKILL.md, 커밋, 채팅 결과에 옮겨 적지 않는다.
- dev DB는 회사 IP에서만 접속된다. 연결 시간 초과가 나면 회사 네트워크(또는 VPN) 연결을 사용자에게 확인한다.
- 이 컬럼은 트리거로 직접 UPDATE가 막혀 있다. 아래 스크립트가 같은 트랜잭션에 정정 설정을 넣어 변경하고, `dashboard_signup_country_changes`에 이력이 남는다.

```bash
# 조회
uv run ~/.codex/skills/brand-variant-check/scripts/set_country.py --email <로그인 이메일> --auth-type google
# 변경
uv run ~/.codex/skills/brand-variant-check/scripts/set_country.py --email <로그인 이메일> --auth-type google --country JP
```

- 바꾸기 전에 조회로 원래 국가를 기록하고, 비교가 끝나면 같은 스크립트로 원래 국가로 되돌린다.
- 계정은 사용자가 지정한 테스트 계정만 바꾼다. 지정이 없으면 기본 테스트 계정 `dody@thecrispy.com` 구글 로그인(`--email dody@thecrispy.com --auth-type google`, user_profiles id 1217)을 쓴다. 같은 이메일로 카카오·라인·애플 계정도 있으니 `--auth-type`을 빼지 않는다.
- 바꾼 뒤 앱이 국가를 다시 읽도록 앱을 재시작하거나 새로고침한 뒤 캡처한다.
- 결과에 어떤 계정을 어떤 국가로 바꿔 찍었는지, 원래 값으로 되돌렸는지 적는다.

## 결과 보고

- 화면·조건별로 다른 점을 짧게 적고, 브랜드 차이로 의도된 것(색, footer, 메뉴 등)인지 문제인지 구분한다.
- 두 기기는 화면 크기가 다를 수 있다. 줄바꿈·간격 차이가 기기 크기 때문일 수 있으면 그렇게 적고, 필요하면 한 기기에 두 앱을 설치해 같은 기기에서 다시 비교한다.
- 확인하지 못한 화면·조건은 따로 적는다.
