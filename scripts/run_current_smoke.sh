#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(realpath -m "${1:?external output directory required}")"
shift
case "$OUT" in "$ROOT"|"$ROOT"/*) echo 'Output must be outside repo' >&2;exit 1;;esac
mkdir -p "$OUT"
test ! -e "$OUT/native.json" || { echo 'Refusing to overwrite existing proof' >&2;exit 1; }
stage=identity
trap 'code=$?;printf "{\"status\":\"FAIL\",\"stage\":\"%s\",\"exit_code\":%s}\n" "$stage" "$code" >"$OUT/failure.json"' ERR
export CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-2}" CARGO_INCREMENTAL=0
python3 "$ROOT/scripts/verify_fixtures.py"
python3 "$ROOT/scripts/verify_current_identity.py" >"$OUT/identity.json"
stage=native-build
cd "$ROOT/consumers/current-native"
cargo +1.97.1 fmt --all -- --check
cargo +1.97.1 clippy --locked --all-targets -- -D warnings
stage=native-shared
cargo +1.97.1 run --locked --bin shared-native -- "$ROOT/fixtures/cases/shared-pgn-rich-001.pgn" "$OUT/fixture.pbyte" "$OUT/export.pgn" >"$OUT/native.json"
stage=native-drivers
cargo +1.97.1 run --locked --bin driver-wire -- "$ROOT/fixtures/imported" "$ROOT/fixtures/cases/shared-pgn-rich-001.pgn" "$OUT" >"$OUT/driver-wire.json"
stage=node-install
cd "$ROOT/consumers/current-js"
npm ci --ignore-scripts --no-audit --no-fund
stage=node-interchange
node check-node.mjs "$ROOT" "$OUT" >"$OUT/node.json"
for browser in "$@";do stage="browser-$browser";node check-browser.mjs "$ROOT" "$OUT" "$browser" >"$OUT/browser-$browser.json";done
stage=independent-oracle
python3 -m venv "$OUT/oracle-venv"
"$OUT/oracle-venv/bin/pip" -q install --require-hashes -r "$ROOT/scripts/oracle-requirements.txt"
"$OUT/oracle-venv/bin/python" "$ROOT/scripts/independent_pgn_oracle.py" "$ROOT/fixtures/cases/shared-pgn-rich-001.pgn" "$ROOT/fixtures/cases/shared-pgn-rich-001.expected.json" "$OUT/export.pgn" "$OUT/native.json" >"$OUT/independent.json"
"$OUT/oracle-venv/bin/python" "$ROOT/scripts/test_oracle_negative.py" "$OUT/native.json" "$OUT/export.pgn"
"$OUT/oracle-venv/bin/python" "$ROOT/scripts/qualify_current.py" "$OUT" "$@"
(cd "$OUT";sha256sum *.json *.pgn > SHA256SUMS)
