#!/bin/sh
set -eu

usage() {
  printf '%s\n' "Usage: ./install.sh [--codex|--claude|--both] [--dry-run]"
}

host=""
dry_run="false"

for arg in "$@"; do
  case "$arg" in
    --codex) host="codex" ;;
    --claude) host="claude" ;;
    --both) host="both" ;;
    --dry-run) dry_run="true" ;;
    -h|--help) usage; exit 0 ;;
    *) usage; exit 2 ;;
  esac
done

if [ -z "$host" ]; then
  usage
  exit 2
fi

marketplace_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
selector="freecad-production-suite@cad-skills"

run() {
  printf '+'
  printf ' %s' "$@"
  printf '\n'
  if [ "$dry_run" = "false" ]; then
    "$@"
  fi
}

case "$host" in
  codex)
    run codex plugin marketplace add "$marketplace_root"
    run codex plugin add "$selector"
    ;;
  claude)
    run claude plugin marketplace add "$marketplace_root"
    run claude plugin install "$selector"
    ;;
  both)
    run codex plugin marketplace add "$marketplace_root"
    run codex plugin add "$selector"
    run claude plugin marketplace add "$marketplace_root"
    run claude plugin install "$selector"
    ;;
esac

printf '%s\n' "Installation complete. Restart the host or begin a new task/session."
