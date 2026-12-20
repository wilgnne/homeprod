#!/usr/bin/env bash
set -euo pipefail

host=${HOMEPROD_CODER_HOST:-homeprod.homeprod.wilgnne.coder}
[[ "$host" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*$ ]] || {
  echo 'Expected a Coder Desktop hostname' >&2
  exit 1
}

# Keep the shared checkout on its current branch. Orca creates the linked worktree.
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=15 \
  -p 22 "vscode@$host" 'bash -se' >&2 <<'REMOTE'
set -eu
cd /workspaces/homeprod
test "$(git rev-parse --show-toplevel)" = "$PWD"
case "$(git remote get-url origin)" in
  git@github.com:wilgnne/homeprod.git|https://github.com/wilgnne/homeprod|https://github.com/wilgnne/homeprod.git) ;;
  *) echo 'Expected the homeprod origin' >&2; exit 1 ;;
esac
gh auth token >/dev/null
GIT_TERMINAL_PROMPT=0 git -c url.https://github.com/.insteadOf=git@github.com: fetch origin
REMOTE

printf '{"schemaVersion":1,"connection":{"type":"ssh","projectRoot":"/workspaces/homeprod","target":{"label":"Homeprod","host":"%s","port":22,"username":"vscode"}}}\n' "$host"
