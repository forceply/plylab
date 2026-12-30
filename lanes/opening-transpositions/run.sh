#!/usr/bin/env bash
set -euo pipefail
lane="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$lane/../.." && pwd)"
receipt="$1"
test ! -e "$receipt"
mkdir -p "$receipt"
receipt="$(realpath "$receipt")"
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/plylab-openings-run.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$repo"
export CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
{
  git rev-parse HEAD
  uname -a
  rustc +1.97.1 -vV
  python3 --version
} > "$receipt/environment.txt"
python3 -m venv "$work/venv"
py="$work/venv/bin/python"
"$work/venv/bin/pip" install --disable-pip-version-check --require-hashes -r scripts/oracle-requirements.txt
"$py" "$lane/oracle.py" generate "$work/derived" > "$receipt/generation.json"
python3 "$lane/verify_identity.py" "$work/derived" > "$receipt/identity.json"
cargo +1.97.1 fmt --manifest-path "$lane/native/Cargo.toml" --check
cargo +1.97.1 clippy --locked --manifest-path "$lane/native/Cargo.toml" -- -D warnings
cargo +1.97.1 build --locked --manifest-path "$lane/native/Cargo.toml"
"$CARGO_TARGET_DIR/debug/plylab-opening-transpositions" "$work/derived/opening-paths.pgn" "$work/derived/expected.json" "$work/database" > "$receipt/native.json"
"$py" "$lane/oracle.py" check "$work/derived/expected.json" "$receipt/native.json" > "$receipt/oracle.json"
cp "$work/derived/expected.json" "$receipt/expected.json"
(cd "$receipt" && sha256sum *.json *.txt > SHA256SUMS)
printf 'PASS\n' > "$receipt/result.txt"
