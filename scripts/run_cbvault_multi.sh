#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.."&&pwd)"
out="$1"; mode="${2:-smoke}"
test ! -e "$out"; mkdir -p "$out"; out="$(realpath "$out")"
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/plylab-cb-multi.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$root"
export CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0
python3 scripts/verify_current_identity.py > "$out/registry-identity.json"
python3 -m venv "$work/venv"
"$work/venv/bin/pip" install --require-hashes -r scripts/oracle-requirements.txt
python3 scripts/fixture-generators/generate_cbvault_multi.py "$work/fixtures" > "$out/source.json"
cargo +1.97.1 fmt --manifest-path consumers/current-native/Cargo.toml --check
cargo +1.97.1 clippy --locked --manifest-path consumers/current-native/Cargo.toml --bin cbvault-multi -- -D warnings
cargo +1.97.1 build --locked --manifest-path consumers/current-native/Cargo.toml --bin cbvault-multi
"$CARGO_TARGET_DIR/debug/cbvault-multi" "$work/fixtures" "$out" > "$out/native.json"
(cd consumers/current-js && npm ci --ignore-scripts --no-audit --no-fund)
node consumers/current-js/check-cbvault-multi.mjs "$work/fixtures" "$out"
"$work/venv/bin/python" scripts/cbvault_multi_oracle.py native "$out" > "$out/independent.json"
if [[ "$mode" == extended ]]; then
  revision=f3c8b88ecac269c6e84f42d385daa17ac6182b5c
  git init -q "$work/oschess"
  git -C "$work/oschess" fetch --depth=1 https://github.com/asavis/oschess-cb-bridge.git "$revision"
  git -C "$work/oschess" checkout --detach FETCH_HEAD
  test "$(git -C "$work/oschess" rev-parse HEAD)" = "$revision"
  printf '%s\n' "$revision" > "$out/oschess-revision.txt"
  (cd "$work/oschess" && CARGO_TARGET_DIR="$work/oracle-target" cargo +1.97.1 build --locked --release -p cbtool) > "$out/oschess-build.log" 2>&1
  oracle="$work/oracle-target/release/cbtool"
  sha256sum "$oracle" > "$out/oschess-executable.sha256"
  for family in classic modern; do
    ext=cbh; [[ "$family" != modern ]] || ext=2cbh
    db="$work/fixtures/common/$family/fixture.$ext"
    code=0; timeout 60 "$oracle" info "$db" > "$out/oschess-$family.info.txt" 2>&1 || code=$?
    printf '%s\n' "$code" > "$out/oschess-$family.info.status"
    code=0; timeout 60 "$oracle" verify "$db" > "$out/oschess-$family.verify.txt" 2>&1 || code=$?
    printf '%s\n' "$code" > "$out/oschess-$family.verify.status"
    code=0; timeout 60 "$oracle" pgn "$db" --out "$out/oschess-$family.pgn" > "$out/oschess-$family.log" 2>&1 || code=$?
    printf '%s\n' "$code" > "$out/oschess-$family.status"
  done
  "$work/venv/bin/python" scripts/cbvault_multi_oracle.py competitor "$out" > "$out/competitor.json"
fi
(cd "$out" && sha256sum *.json *.pgn > SHA256SUMS)
