#!/usr/bin/env bash
# One reusable repo template - never hand-build throwaway repos, never git reset a dirty repo.
# Called fresh every trial: make_repo <path>

make_repo () {
  local dir="$1"
  rm -rf "$dir"
  mkdir -p "$dir" && cd "$dir"
  git init -q
  git config user.email "test@test.local"
  git config user.name "test"
  echo "init" > README.md
  git add README.md
  git commit -q -m "init"
  cd - > /dev/null
}
