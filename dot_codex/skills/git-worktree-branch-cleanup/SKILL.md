---
name: git-worktree-branch-cleanup
description: '"워크트리 정리", "worktree 전부 정리", "로컬 브랜치 정리"처럼 저장소의 로컬 git worktree나 로컬 브랜치를 정리하라는 요청에 사용한다. 각 worktree·브랜치의 미커밋 변경, 미push 커밋, PR 병합 여부를 조사해 안전한 것과 작업이 사라질 수 있는 것으로 나눠 보고하고, 사용자가 고른 범위만 지운다. 원격 브랜치는 건드리지 않는다.'
---

# 로컬 worktree·브랜치 정리

조사는 확인 없이 바로 하고, 삭제는 범위를 사용자에게 확인받은 뒤 한다. 질문은 한 번에 하나만 한다.

## 1. worktree 조사

- `git worktree list --porcelain`으로 원본 외 worktree를 모두 나열한다. Codex(`~/.codex/worktrees`), Cursor(`~/.cursor/worktrees`), Claude(`.claude/worktrees`, `/private/tmp/.../scratchpad`), 수동으로 만든 폴더가 섞여 있다.
- worktree마다 확인한다.
  - 미커밋 변경: `git -C <경로> status --porcelain`
  - 브랜치면 upstream 대비 미push 수. upstream이 없거나 `[gone]`이면 `git rev-list --count <브랜치> --not --remotes`
  - detached면 `git rev-list --count HEAD --not --remotes`
  - 원격에 없는 커밋은 `git cherry origin/development <ref>`로 내용이 이미 반영됐는지 본다.
  - 마지막 수정일(`stat`)
- `AGENTS.md`의 `# This is NOT the Next.js you know` 제목 변경 한 줄은 `next dev`가 자동으로 만든 것이라 작업으로 치지 않는다.
- zsh에서는 `for x in "a b"; do set -- $x`로 단어가 나뉘지 않는다. 두 값을 묶어 돌릴 때는 `while read a b; do ...; done <<'EOF'`를 쓴다.

## 2. worktree 보고와 확인

- A(지워도 잃을 게 없음)와 B(미커밋 변경·원격에 없는 커밋이 있음)로 나눠 표로 보고한다. 경로와 남은 것을 적는다.
- 다른 Claude 세션의 scratchpad worktree는 그 세션이 아직 작업 중일 수 있다고 알린다.
- GitKraken이 실행 중이면(`ps aux | grep -i gitkraken`) 지울 경로의 탭을 먼저 닫아 달라고 안내한다.
- 추천은 A만 지우는 것이고, 어느 그룹을 지울지 하나만 묻는다.

## 3. worktree 삭제

- `git worktree remove <경로>`로 하나씩 지우고, 결과를 OK·FAIL로 출력한다.
- 미커밋 변경이 있는 worktree는 지우기 전에 `git -C <경로> diff HEAD > <scratchpad>/worktree-backup/<이름>.patch`로 백업한다. untracked 파일 수도 확인한다. 그 뒤 `--force`로 지운다.
- 원격에 없는 커밋이 있던 worktree는 끝 커밋 해시를 보고해 복구할 수 있게 한다.
- 마지막에 `git worktree prune`과 `git worktree list`로 결과를 확인한다.
- 상위 worktrees 폴더를 통째로 지우지 않는다. 빈 폴더가 남으면 알리기만 한다.

## 4. 로컬 브랜치 조사

- `git fetch --prune origin` 뒤 `git for-each-ref refs/heads`로 브랜치별 upstream 상태(`[gone]`, behind), 원격 브랜치 존재, `--not --remotes` 커밋 수, 이 브랜치를 쓰는 worktree를 모은다.
- squash 병합은 `git cherry`로 잡히지 않는다. 원격이 없거나 미반영으로 나오는 브랜치는 `gh pr list --head <브랜치> --state all`로 PR 병합 여부를 보고, `gh pr view <번호> --json headRefOid`와 로컬 끝 커밋이 같은지 비교한다.
- PR 이후 로컬 커밋이 더 있으면 같은 제목의 커밋이 원격에 있는지 `git log --remotes -F --grep`로 확인한다.

## 5. 브랜치 보고와 삭제

- 다음으로 나눠 표로 보고한다.
  - ① 원격 브랜치는 없지만 PR이 병합됐거나 같은 내용이 원격에 있음
  - ② 원격에도 있고 모두 push됨. 로컬에서 지워도 `git switch`로 다시 받을 수 있다.
  - ③ 남은 worktree가 쓰는 중이라 지금 지울 수 없음
  - 유지: `development`, `main`, `prod-deploy`, `dev-deploy`, 앱 저장소의 버전별 브랜치(`1.1.0/dev`, `1.1.0/release`처럼 `<버전>/dev`·`<버전>/release` 형식)와 현재 브랜치. 원격에 있어도 삭제 후보에 넣지 않는다.
- 삭제 범위를 하나만 묻고, 고른 브랜치만 `git branch -D`로 지운다.
- 출력의 `(was 해시)`로 `git branch <이름> <해시>` 복구 방법을 알려준다.
- 원격 브랜치 삭제(`git push --delete`)는 하지 않는다.

## 6. 마무리 보고

- 지운 것, 남은 worktree·브랜치, 백업 패치 경로(전체 절대 경로, 재부팅 시 지워질 수 있음), 복구용 해시를 짧게 정리한다.
- 지운 경로가 GitKraken에 남아 오류가 나면 탭만 닫고 `Initialize repository`를 누르지 말라고 안내한다.
