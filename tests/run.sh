#!/usr/bin/env bash
# Builds the site and tests it against a throwaway local Postgres. Needs Postgres 15+ and Playwright.
set -euo pipefail
cd "$(dirname "$0")/.."
BIN=${PG_BIN:-$(ls -d /usr/lib/postgresql/*/bin | tail -1)}
DIR=$(mktemp -d); run=(); if [ "$(id -u)" = 0 ]; then chown postgres "$DIR"; run=(runuser -u postgres --); fi
trap '"${run[@]}" "$BIN/pg_ctl" -D "$DIR/db" -m immediate stop >/dev/null; rm -rf "$DIR"' EXIT
"${run[@]}" "$BIN/initdb" -D "$DIR/db" -U postgres -A trust >/dev/null
"${run[@]}" "$BIN/pg_ctl" -D "$DIR/db" -o "-p 54398 -k $DIR" -l "$DIR/log" -w start >/dev/null
[ -d node_modules/pg ] || npm install --no-save --no-package-lock pg
VITE_SUPABASE_URL=http://localhost:54399 VITE_SUPABASE_ANON_KEY=anon npx vite build --logLevel error
TEST_DB=postgres://postgres@localhost:54398/postgres node tests/v5.test.cjs
