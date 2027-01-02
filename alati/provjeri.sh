#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 alati/svijet.py
node test/test_svijet.mjs
node test/test_migracije.cjs
(cd alati && python3 build.py && python3 seed.py)
git diff --exit-code --stat -- index.html docs/index.html db/seed.sql
if [[ "${GITHUB_ACTIONS:-}" == true ]]; then
  # Izolirani PostgreSQL na Ubuntu runneru. Ne koristi produkcijsku vezu.
  pg_virtualenv bash -euc '
    for file in db/migrations/*.sql db/seed.sql db/tests/test_prvenstva.sql db/tests/test_rijetkost.sql; do
      psql -X -q -v ON_ERROR_STOP=1 -d postgres -f "$file"
    done
  '
fi
