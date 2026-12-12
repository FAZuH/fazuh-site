#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

case "${1:-dev}" in
  dev) exec python3 -m http.server "${2:-8080}" --bind 127.0.0.1 --directory public ;;
  lint)
    for file in public/*.js; do
      node --check "$file"
    done
    bash scripts/test-rm-safe.sh
    git diff --check
    ;;
  *) echo "Usage: ./dev.sh [dev [port] | lint]" >&2; exit 1 ;;
esac
