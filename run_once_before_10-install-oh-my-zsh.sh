#!/bin/bash
# oh-my-zsh와 .zshrc가 쓰는 플러그인을 설치한다. 이미 있으면 건너뛴다.
# (chezmoi apply 때 한 번만 실행됨)
set -euo pipefail

if [ ! -d "$HOME/.oh-my-zsh" ]; then
  echo "[dotfiles] oh-my-zsh 설치"
  git clone --depth 1 https://github.com/ohmyzsh/ohmyzsh.git "$HOME/.oh-my-zsh"
fi

CUSTOM="$HOME/.oh-my-zsh/custom/plugins"
for repo in zsh-users/zsh-autosuggestions zsh-users/zsh-syntax-highlighting; do
  name="${repo#*/}"
  if [ ! -d "$CUSTOM/$name" ]; then
    echo "[dotfiles] $name 플러그인 설치"
    git clone --depth 1 "https://github.com/$repo.git" "$CUSTOM/$name"
  fi
done
