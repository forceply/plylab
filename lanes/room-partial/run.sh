#!/usr/bin/env bash
set -euo pipefail
lane="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$lane/../.." && pwd)"
receipt="$1"
test ! -e "$receipt"
mkdir -p "$receipt"
receipt="$(realpath "$receipt")"
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/plylab-room-run.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$repo"
export CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
{
  git rev-parse HEAD
  uname -a
  rustc +1.97.1 -vV
  node --version
  python3 --version
} > "$receipt/environment.txt"
python3 "$lane/verify_identity.py" > "$receipt/identity.json"
cargo +1.97.1 fmt --manifest-path "$lane/native/Cargo.toml" --check
cargo +1.97.1 clippy --locked --manifest-path "$lane/native/Cargo.toml" -- -D warnings
cargo +1.97.1 build --locked --manifest-path "$lane/native/Cargo.toml"
"$CARGO_TARGET_DIR/debug/plylab-room-native" "$lane/room-partial-001.json" > "$receipt/native.json"
cp "$lane/js/"{package.json,package-lock.json,check.mjs} "$work/"
(cd "$work" && npm ci --ignore-scripts --no-audit --no-fund)
node "$work/check.mjs" "$lane/room-partial-001.json" > "$receipt/wasm.json"
python3 "$lane/oracle.py" "$lane/room-partial-001.json" "$receipt/native.json" "$receipt/wasm.json" > "$receipt/oracle.json"
(cd "$receipt" && sha256sum *.json *.txt > SHA256SUMS)
printf 'PASS\n' > "$receipt/result.txt"
