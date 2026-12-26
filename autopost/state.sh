#!/usr/bin/env bash
# The autopost-state branch holds the uploaded videos and the encrypted logins.
#   state.sh open   copy its files to $RUNNER_TEMP/state
#   state.sh save   commit and push them if they changed
# It never checks the branch out: the workflows use a sparse checkout, which would hide the files.
set -euo pipefail
branch=autopost-state
state="$RUNNER_TEMP/state"

if [ "$1" = open ]; then
  mkdir -p "$state"
  code=0
  git ls-remote --exit-code --heads origin "$branch" >/dev/null || code=$?
  if [ "$code" = 2 ]; then exit 0; fi # 2 = the branch does not exist yet
  if [ "$code" != 0 ]; then exit "$code"; fi
  git fetch --depth 1 origin "$branch"
  git rev-parse FETCH_HEAD >"$RUNNER_TEMP/state-commit"
  for file in $(git ls-tree --name-only FETCH_HEAD); do
    git show "FETCH_HEAD:$file" >"$state/$file"
  done
else
  if [ -z "$(ls -A "$state" 2>/dev/null)" ]; then exit 0; fi
  tree=$(for path in "$state"/*.json; do
    printf '100644 blob %s\t%s\n' "$(git hash-object -w "$path")" "$(basename "$path")"
  done | git mktree)
  parent=()
  if [ -f "$RUNNER_TEMP/state-commit" ]; then
    parent=(-p "$(cat "$RUNNER_TEMP/state-commit")")
    if [ "$(git rev-parse "${parent[1]}^{tree}")" = "$tree" ]; then exit 0; fi
  fi
  commit=$(git commit-tree "$tree" "${parent[@]}" -m "Update autopost state")
  git push origin "$commit:refs/heads/$branch"
fi
