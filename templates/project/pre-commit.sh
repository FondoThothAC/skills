#!/usr/bin/env bash
set -euo pipefail

# ai-creator-kit pre-commit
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

# Documentación determinista (0 tokens): wiki + GraphML + Obsidian en el MISMO commit
if [ -f ".agents/tools/generate_docs_graph.py" ]; then
  python3 .agents/tools/generate_docs_graph.py . && git add docs/architecture.graphml docs/wiki docs/obsidian 2>/dev/null || true
fi

# Cambio grande: recordar los 12 *DD
changed=$(git diff --cached --numstat | awk '{s+=$1+$2} END {print s+0}')
if [ "${changed:-0}" -gt 500 ]; then
  echo "[pre-commit] AVISO: cambio grande (${changed} líneas). Actualiza docs/dd/: TDD BDD ATDD SDD DDD MDD IDD ADD EDD CDD PDD UXDD (en paralelo)."
fi

# Encadenar hook previo del usuario si existe
if [ -x ".git/hooks/pre-commit.user" ]; then
  .git/hooks/pre-commit.user
fi

echo "[pre-commit] Todo en orden."
