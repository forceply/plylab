#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(realpath -m "${1:?external output directory required}")"
case "$OUT" in "$ROOT"|"$ROOT"/*) echo 'Output must be outside repo' >&2;exit 1;;esac
mkdir -p "$OUT"
test ! -e "$OUT/receipt.json" && test ! -e "$OUT/fixture.pbyte" || { echo 'Refusing to overwrite existing proof' >&2;exit 1; }
stage=initial-verification
failure_receipt() {
  local code="$1"
  python3 - "$OUT" "$stage" "$code" "$ROOT" <<'PYFAIL'
import json,pathlib,subprocess,sys
out,stage,code,root=sys.argv[1:];p=pathlib.Path(out)/'failure.json'
p.write_text(json.dumps({'schema_version':2,'case_id':'shared-pgn-rich-001','cohort':'previous-plybyte-030-native-pgn-032','status':'FAIL','failed_stage':stage,'exit_code':int(code),'suite_revision':subprocess.check_output(['git','-C',root,'rev-parse','HEAD'],text=True).strip(),'note':'See actual failing command/log; no correctness acceptance'},indent=2)+'\n')
PYFAIL
}
trap 'failure_receipt "$?"' ERR
export CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-2}" CARGO_INCREMENTAL=0
python3 "$ROOT/scripts/verify_fixtures.py"
python3 "$ROOT/scripts/verify_cohort_lock.py" "$ROOT/manifests/cohorts/previous-plybyte-030-native-pgn-032.json" "$ROOT/consumers/previous-native/Cargo.lock" > "$OUT/lock-identity.json"
cd "$ROOT/consumers/previous-native"
stage=native-build-and-checks
cargo +1.97.1 fmt --all -- --check
cargo +1.97.1 clippy --locked --all-targets -- -D warnings
stage=native-workflow
cargo +1.97.1 run --locked -- "$ROOT/fixtures/cases/shared-pgn-rich-001.pgn" "$OUT/fixture.pbyte" "$OUT/export.pgn" > "$OUT/native.json"
# Separate GPL independent Python chess package; no linkage or product dependency.
stage=independent-oracle-install
python3 -m venv "$OUT/oracle-venv"
"$OUT/oracle-venv/bin/pip" -q install --require-hashes -r "$ROOT/scripts/oracle-requirements.txt"
stage=independent-expected-tree
"$OUT/oracle-venv/bin/python" "$ROOT/scripts/independent_pgn_oracle.py" "$ROOT/fixtures/cases/shared-pgn-rich-001.pgn" "$ROOT/fixtures/cases/shared-pgn-rich-001.expected.json" "$OUT/export.pgn" "$OUT/native.json" > "$OUT/independent.json"
"$OUT/oracle-venv/bin/python" "$ROOT/scripts/test_oracle_negative.py" "$OUT/native.json" "$OUT/export.pgn"
stage=receipt-admission
"$OUT/oracle-venv/bin/python" "$ROOT/scripts/qualify_receipt.py" "$OUT/independent.json" "$OUT/receipt.json"
(cd "$OUT";sha256sum native.json independent.json receipt.json lock-identity.json export.pgn > SHA256SUMS)
