---
name: adult-verification-dev
description: crushpop·offblank dev 환경에서 테스트 계정의 성인인증(KCP 인증·해외 팝업 동의)을 넣거나 해제하거나 만료시켜 화면을 테스트할 때 사용한다("성인인증 넣어줘", "성인인증 풀어줘", "미인증 상태로 테스트", "인증 만료 상태 만들어줘", "세이프 모드 켜/꺼"). dev DB를 직접 수정하는 스크립트로 상태를 바꾸고 전후 상태를 보고한다.
---

# dev 성인인증 상태 전환

## 전제

- 대상은 dev DB(`db-crushpop-dev...rds.amazonaws.com`)뿐이다. crushpop과 offblank dev는 같은 DB·같은 계정을 쓰므로 한 번 바꾸면 두 브랜드에 함께 반영된다.
- 접속 정보는 `~/.config/crushpop/dev-db.env`(권한 600)의 `POSTGRES_URL`에 있다. 비밀번호를 대화·커밋·문서에 옮겨 적지 않는다.
- 회사 IP에서만 접속된다. 연결 시간 초과가 나면 `dev-db-test` 스킬의 `VPN 제어`에 따라 해외 VPN을 잠시 끄고, 그래도 안 되면 회사 네트워크 연결을 사용자에게 요청한다.
- 스크립트는 주소에 `-dev.`가 없으면 실행을 거부한다. 운영 DB에 같은 작업을 하지 않는다.

## 판정 규칙 (BE `services/adult_consent.py`, `database/dao/identity_dao.py`)

- 가입 국가 `KR` → KCP 방식: `user_identity_verification_states` → `identity_verification_events` → `identity_profiles.adult_verified_at`이 365일 이내면 성인.
- 가입 국가 그 외(JP, TW 등) → 팝업 동의 방식: `user_profiles.adult_consent_at`이 있고 `adult_consent_version`이 현재 버전과 같으면 성인.
- 성인이 아니면 `safe_only`가 저장값과 무관하게 true로 응답된다. 가입 국가는 DB 트리거로 바뀌지 않으므로 방식을 바꾸려면 다른 국가로 가입한 테스트 계정을 쓴다.
- 규칙이 바뀌었을 수 있으니 처음 쓸 때 `git -C ~/project/crispy-chatbot show origin/development:services/adult_consent.py`로 확인한다. 로컬 BE 체크아웃은 오래됐을 수 있어 `origin/development`를 기준으로 본다.

## 실행

```bash
PY=$HOME/project/crispy-chatbot/.venv/bin/python
S=~/.codex/skills/adult-verification-dev/scripts/adult_verification.py
$PY -I $S status --email <로그인 이메일>
```

대상 지정은 `--email`, `--user-id`, `--public-id` 중 하나다. 이메일에 계정이 여러 개 걸리면 목록을 출력하고 멈추므로 `--user-id`로 다시 실행한다.

| 목적 | 명령 |
| --- | --- |
| 현재 상태 보기 | `status` |
| 성인인증 넣기(가입 국가 기준 자동) | `verify` |
| 인증 만료 상태 | `verify --days-ago 400` |
| KCP 본인인증만 됨(미성년) | `verify --identity-only` |
| 구버전 동의(재동의 필요) 상태 | `verify --method consent --consent-version old-version` |
| 성인인증 해제 | `unverify` (KCP와 동의를 모두 지우려면 `--method both`) |
| 세이프 모드 저장값 변경 | `safe-only --safe-only on|off` (verify와 같이 줄 수도 있음) |

- `--method kcp|consent|both`로 가입 국가와 무관하게 특정 데이터만 바꿀 수 있다. 판정에는 가입 국가의 방식만 쓰인다.
- KCP 넣기는 `ci`가 `devtest-`로 시작하는 가짜 `identity_profiles`·event·state를 만든다. 해제나 다시 넣기를 하면 스크립트가 만든 `devtest-` 데이터를 지운다.
- 실제 KCP 인증이 있던 계정을 해제하면 `BACKUP(real KCP state)` 줄을 출력한다. 이 값(`identity_profile_id`, `last_verification_event_id`)을 사용자에게 알려 두고, 복구 요청 시 `user_identity_verification_states`에 그대로 다시 넣는다.
- 성인인증 보상(`adult_verification_reward_*`)과 실제 KCP 거래 기록은 만들지 않는다. 보상 지급 흐름은 이 스크립트로 테스트하지 않는다.

## 절차

1. 사용자가 계정을 지정하지 않았으면 `dev-db-test` 스킬의 `사용자 본인 계정`을 쓰고, 등록된 계정이 없으면 묻는다. `status`로 가입 국가와 현재 상태를 먼저 보고한다.
2. 요청한 상태로 바꾼다. 출력의 `before`/`after`에서 `adult_content_allowed`, `safe_only(effective)`, `kcp`, `consent`를 확인한다.
3. 화면 확인: 웹은 페이지를 새로고침하면 `/api/auth/session`이 프로필을 다시 받아 세션을 갱신한다. 반영되지 않으면 재로그인한다. 앱은 프로필 화면 재진입 또는 재로그인 후 확인한다.
4. 테스트를 위해 성인인증을 넣었으면 테스트가 끝나도 해제하지 않고 그대로 둔다. 사용자가 되돌리라고 할 때만 되돌리고, 바꾼 계정과 최종 상태를 보고한다.
5. e2e 계정(`auth_type='e2e_test'`)처럼 다른 사람이나 자동화가 쓰는 계정을 바꿨으면 작업 직후 원래 상태로 되돌린다.
