#!/usr/bin/env bash
# The autopost-state branch holds the uploaded videos and the encrypted logins.
#   state.sh open   put it in $RUNNER_TEMP/state
#   state.sh save   commit and push what changed there
set -euo pipefail
branch=autopost-state
state="$RUNNER_TEMP/state"

if [ "$1" = open ]; then
  code=0
  git ls-remote --exit-code --heads origin "$branch" >/dev/null || code=$?
  if [ "$code" = 0 ]; then
    git fetch --depth 1 origin "$branch"
    git worktree add --detach "$state" FETCH_HEAD
  elif [ "$code" = 2 ]; then # 2 = the branch does not exist yet
    git worktree add --detach "$state"
    git -C "$state" checkout --quiet --orphan "$branch"
    git -C "$state" rm -rfq .
  else
    exit "$code"
  fi
else
  cd "$state" || exit 0
  for file in state.json logins.json; do
    if [ -f "$file" ]; then git add "$file"; fi
  done
  if git diff --cached --quiet; then exit 0; fi
  git commit --quiet -m "Update autopost state"
  git push origin "HEAD:refs/heads/$branch"
fi
