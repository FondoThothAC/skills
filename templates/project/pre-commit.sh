#!/usr/bin/env bash
set -euo pipefail

echo "[pre-commit] Ejecutando rieles deterministas..."

if [ -f "go.mod" ]; then
  unformatted=$(gofmt -l . 2>/dev/null || true)
  if [ -n "$unformatted" ]; then
    echo "[pre-commit] Ejecuta gofmt -w en: $unformatted"
    exit 1
  fi
  go vet ./...
  go test -race ./...
fi

if [ -f "Cargo.toml" ]; then
  cargo fmt --check
  cargo clippy -- -D warnings
  cargo test
fi

if [ -f "CMakeLists.txt" ] && [ -d "build" ]; then
  cmake --build build
fi

if [ -f "package.json" ]; then
  if grep -q '"lint"' package.json; then
    npm run lint --if-present
  fi
  if grep -q '"typecheck"' package.json; then
    npm run typecheck --if-present
  elif [ -f "tsconfig.json" ]; then
    npx tsc --noEmit
  fi
fi

php_files=$(git diff --cached --name-only --diff-filter=ACM | grep '\.php$' || true)
if [ -n "$php_files" ]; then
  for f in $php_files; do
    php -l "$f"
  done
fi

echo "[pre-commit] Todo en orden."
