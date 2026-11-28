# dotfiles

회사 맥과 집 맥의 AI·터미널·개발 설정을 [chezmoi](https://www.chezmoi.io/)로 동기화한다.

- 1시간마다 `~/.local/bin/dotfiles-sync`가 자동으로 올리고(push) 받아서 적용한다. 로그: `~/Library/Logs/dotfiles-sync.log`
- 비밀값(토큰, `.env`, SSH 개인키, `~/.claude.json`, `~/.codex/config.toml`)은 동기화하지 않는다. 목록: `.chezmoiignore`
- 템플릿 파일(`~/.claude/settings.json`, `~/.gitconfig`)은 자동으로 올라가지 않는다. 바뀌면 알림이 온다.

---

## 새 맥(집 맥) 복원 순서

> 각 단계가 끝나면 다음으로 넘어간다. 명령어는 터미널(기본 "터미널" 앱)에 한 줄씩 붙여 넣는다.

### 1. 개발 기본 도구(git 포함) 설치

```bash
xcode-select --install
```
- 맥에 git·컴파일러를 설치하는 애플 공식 도구. 이미 있으면 "already installed"가 나온다.

### 2. Homebrew 설치

이미 있으면(`brew --version`이 나오면) 건너뛴다. 없으면 https://brew.sh 첫 화면의 설치 명령을 복사해 실행한다.
설치가 끝나면 화면 마지막의 **Next steps** 안내(두 줄)를 그대로 실행해 `brew` 명령을 쓸 수 있게 한다.

### 3. chezmoi·GitHub CLI·mise 설치

```bash
brew install chezmoi gh mise
```

### 4. GitHub 개인 계정(dodody) 로그인

```bash
gh auth login
```
- 질문에는 `GitHub.com` → `HTTPS` → `Yes`(git 인증에 사용) → `Login with a web browser` 순으로 답한다.
- 브라우저에서 **dodody** 계정으로 승인한다. (private 저장소인 dotfiles를 받기 위해 필요)

### 5. 기존 설정 파일 백업

```bash
mkdir -p ~/dotfiles-backup && cp -p ~/.zshrc ~/.zprofile ~/.gitconfig ~/.p10k.zsh ~/dotfiles-backup/ 2>/dev/null; ls ~/dotfiles-backup
```
- 집 맥에 원래 있던 설정을 덮어쓰기 전에 보관해 둔다. 문제가 생기면 여기서 되돌린다.

### 6. dotfiles 받기 → 바뀔 내용 미리 보기 → 적용

```bash
chezmoi init https://github.com/dodody/dotfiles.git
```
```bash
chezmoi diff
```
- 집 맥의 파일이 어떻게 바뀌는지 보여준다. `q`를 누르면 빠져나온다.

```bash
chezmoi apply
```
- 설정 파일이 깔리고, oh-my-zsh·플러그인 설치와 1시간 자동 동기화 등록이 함께 실행된다.
- 덮어쓸지 묻는 질문이 나오면 백업했으므로 `overwrite`를 고른다.

### 7. 터미널을 완전히 닫았다가 새로 열기

새 설정(`.zshrc`, mise)은 새 터미널부터 적용된다.

### 8. 언어 버전 설치 (Node·Ruby·CocoaPods)

```bash
mise install
```
- `~/.config/mise/config.toml`에 적힌 버전(node 24.11.1, ruby 4.0.5, cocoapods 1.17.0)을 설치한다.

### 9. 프로그램 일괄 설치 (Brewfile)

```bash
brew bundle --global
```
- `~/.Brewfile` 목록(awscli, gh, openjdk@17, android-studio, pnpm 등)을 설치한다. 오래 걸릴 수 있다.

### 10. 개인 GitHub SSH 키 만들기 (사이드 프로젝트 push용)

`~/.ssh/config`의 `github-personal` 별명이 쓰는 키를 이 맥에서 새로 만든다. (개인키는 동기화하지 않는다)

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_github_personal -C "home-mac"
```
- 암호(passphrase)는 비워 두고 Enter. (자동 동기화가 사람 입력 없이 동작해야 하므로)

```bash
gh auth refresh -h github.com -s admin:public_key && gh ssh-key add ~/.ssh/id_ed25519_github_personal.pub --title "home-mac"
```
```bash
ssh -T git@github-personal
```
- `Hi dodody!`가 나오면 성공.

### 11. 앱 설치·로그인 (Brewfile에 없는 것)

- **VS Code**: 설치 후 왼쪽 아래 계정 아이콘 → `Backup and Sync Settings…` → GitHub **dodody**로 로그인 → 충돌 창이 나오면 `Accept Remote`(클라우드 설정 받기)
- **iTerm2**, **Claude Code**, **Codex**: 각 공식 사이트 안내대로 설치하고 로그인 (로그인 정보는 동기화하지 않음)
- Figma 등 MCP 연결은 각 앱에서 다시 로그인한다.

### 12. 확인

새 터미널에서:

```bash
node -v; ruby -v; pod --version; java -version
```
```bash
git config user.email
```
- 홈 폴더에서는 개인 이메일, 회사 저장소(crispyforge) 안에서는 회사 이메일이 나와야 한다.

```bash
tail -5 ~/Library/Logs/dotfiles-sync.log
```
- `----- 끝`이 보이면 자동 동기화가 정상 동작 중이다.

---

## 평소 사용

| 하고 싶은 것 | 방법 |
|---|---|
| 설정 바꾸기 | 원래 파일(`~/.zshrc` 등)을 그냥 고친다. 1시간 안에 자동으로 올라간다 |
| 바로 동기화 | `~/.local/bin/dotfiles-sync` |
| 새 파일을 동기화 대상에 추가 | `chezmoi add <파일>` |
| 동기화 상태 보기 | `chezmoi status`, 로그 `~/Library/Logs/dotfiles-sync.log` |
