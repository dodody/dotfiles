---
name: check-build-errors
description: '"빌드오류 확인", "빌드, 린트 오류 확인", "타입 오류 확인"처럼 빌드·lint·타입 오류 확인을 요청받았을 때 사용한다. crushpop-chatbot-rn·crushpop-chatbot-web에서 변경 파일만 eslint·tsc로 검사하고, 내 변경으로 생긴 오류는 바로 고쳐 다시 검사하며, 기존 오류도 먼저 고쳐 따로 커밋한다.'
---

# 빌드·lint·타입 오류 확인

두 저장소의 `pnpm lint`, `pnpm typecheck`, `pnpm build`는 전체 검사다. 사용자가 전체 검사를 명시하지 않으면 실행하지 않는다.

## 1. 변경 파일 수집

- `git diff --name-only origin/development...HEAD`와 `git status --porcelain`의 파일을 합친다. 기준 브랜치가 다르면 그 브랜치를 쓴다.
- 삭제된 파일을 빼고 `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`만 남긴다.

## 2. lint

- `pnpm exec eslint <변경 파일들>`로 실행한다.

## 3. 타입 검사

- 저장소 루트에 임시 `tsconfig.check.tmp.json`을 만든다. `extends: "./tsconfig.json"`, `files`에는 변경된 `.ts`·`.tsx`, `include: []`로 둔다. 전역 타입 선언(`*.d.ts`, `nativewind-env.d.ts`, `next-env.d.ts` 등)이 루트 `include`에 있으면 `files`에 함께 넣는다.
- `pnpm exec tsc --noEmit -p tsconfig.check.tmp.json`로 실행한다. import된 의존 파일도 함께 검사된다.
- 끝나면 임시 파일을 삭제하고 커밋하지 않는다.

## 4. 변경 내용별 추가 검사

해당 파일이 바뀐 경우에만 실행한다.

- rn 번역 메시지·`scripts/i18n*`: `pnpm test:i18n`
- rn `scripts/ota`: `pnpm test:ota-publisher`
- web 테마·색상 토큰: `pnpm theme:check`
- web 크리에이터 가이드: `pnpm guides:check`
- web 내비게이션·i18n 링크: `pnpm test:navigation-lint`

## 5. 실행하지 않는 것

- rn의 EAS `build:*`, `prebuild:*`는 실행하지 않는다.
- web의 `next build`(`pnpm build`)는 사용자가 실제 빌드를 명시했을 때만 실행한다.
- 실행하지 않은 검사는 보고에 적는다.

## 6. 오류 분류

- 오류 위치가 현재 변경의 diff hunk 안이면 내 변경으로 생긴 오류다.
- 변경하지 않은 파일·줄의 오류는 기존 오류로 분류한다.
- 판단이 애매하면 `git worktree add`로 만든 임시 `origin/development` 체크아웃에서 해당 파일만 같은 방식으로 검사해 비교하고, 임시 worktree는 정리한다. stash나 현재 체크아웃의 브랜치 전환은 하지 않는다.

## 7. 수정과 보고

- 내 변경으로 생긴 오류는 확인을 묻지 않고 바로 고친 뒤 같은 범위로 다시 검사한다. 통과할 때까지 반복한다.
- 기존 오류도 먼저 고치고 같은 범위로 다시 검사한 뒤, 내 변경과 섞지 않고 따로 커밋한다. 확인을 묻지 않는다.
- 보고는 `통과한 검사`, `고친 오류`, `고친 기존 오류와 커밋`, `실행하지 않은 검사`로 나눠 짧게 쓴다. 실행한 명령을 함께 적는다.
