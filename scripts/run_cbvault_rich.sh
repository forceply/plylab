#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.."&&pwd)"; out="$1"; mode="${2:-smoke}"
test ! -e "$out"; mkdir -p "$out"; out="$(realpath "$out")"
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/plylab-cb-rich.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$root"
export CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0
python3 scripts/verify_current_identity.py > "$out/registry-identity.json"
python3 -m venv "$work/venv"
"$work/venv/bin/pip" install --require-hashes -r scripts/oracle-requirements.txt
python3 scripts/fixture-generators/generate_cbvault_multi.py "$work/fixtures" rich > "$out/source.json"
cargo +1.97.1 fmt --manifest-path consumers/current-native/Cargo.toml --check
cargo +1.97.1 clippy --locked --manifest-path consumers/current-native/Cargo.toml --bin cbvault-rich -- -D warnings
cargo +1.97.1 build --locked --manifest-path consumers/current-native/Cargo.toml --bin cbvault-rich
"$CARGO_TARGET_DIR/debug/cbvault-rich" "$work/fixtures" "$out" > "$out/native.json"
(cd consumers/current-js && npm ci --ignore-scripts --no-audit --no-fund)
node consumers/current-js/check-cbvault-rich.mjs "$work/fixtures" "$out"
"$work/venv/bin/python" scripts/cbvault_rich_oracle.py "$out" > "$out/independent.json"
if [[ "$mode" == extended ]]; then
  rev=f3c8b88ecac269c6e84f42d385daa17ac6182b5c
  git init -q "$work/oschess"
  git -C "$work/oschess" fetch --depth=1 https://github.com/asavis/oschess-cb-bridge.git "$rev"
  git -C "$work/oschess" checkout --detach FETCH_HEAD
  test "$(git -C "$work/oschess" rev-parse HEAD)" = "$rev"
  printf '%s\n' "$rev" > "$out/oschess-revision.txt"
  (cd "$work/oschess" && CARGO_TARGET_DIR="$work/oracle-target" cargo +1.98.1 build --locked --release -p cbtool) > "$out/oschess-build.log" 2>&1
  oracle="$work/oracle-target/release/cbtool"; sha256sum "$oracle" > "$out/oschess-executable.sha256"
  for group in classic modern revision5 revision6; do
    ext=2cbh; [[ "$group" != classic ]] || ext=cbh
    code=0; timeout 60 "$oracle" pgn "$work/fixtures/$group/fixture.$ext" --out "$out/oschess-$group.pgn" > "$out/oschess-$group.log" 2>&1 || code=$?
    printf '%s\n' "$code" > "$out/oschess-$group.status"
  done
  "$work/venv/bin/python" scripts/cbvault_rich_oracle.py "$out" --competitor > "$out/competitor.json"
fi
(cd "$out" && sha256sum *.json *.pgn > SHA256SUMS)
