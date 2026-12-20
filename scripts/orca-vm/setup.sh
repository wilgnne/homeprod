#!/usr/bin/env bash
set -euo pipefail

# Validate the devcontainer without starting services on the shared Docker host.
for tool in git gh codex docker; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
gh auth token >/dev/null
codex login status
docker compose version
docker info --format '{{.ServerVersion}}'
