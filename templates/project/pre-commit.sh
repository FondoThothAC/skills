#!/usr/bin/env bash
set -euo pipefail

# Hook ligero pre-commit multi-stack
if [ -f "go.mod" ]; then
  unformatted=$(gofmt -l . 2>/dev/null || true)
  if [ -n "$unformatted" ]; then
    echo "[pre-commit] Ejecuta gofmt en: $unformatted"
    exit 1
  fi
  go vet ./...
fi

if [ -f "package.json" ]; then
  if grep -q '"lint"' package.json; then
    npm run lint --if-present
  fi
fi

php_files=$(git diff --cached --name-only --diff-filter=ACM | grep '\.php$' || true)
if [ -n "$php_files" ]; then
  for f in $php_files; do
    php -l "$f"
  done
fi
