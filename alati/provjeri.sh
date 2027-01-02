#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 alati/svijet.py
node test/test_svijet.mjs
node test/test_migracije.cjs
(cd alati && python3 build.py && python3 seed.py)
git diff --exit-code --stat -- index.html docs/index.html db/seed.sql
