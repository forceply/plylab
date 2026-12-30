#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.."&&pwd)"; out="$1"
test ! -e "$out"; mkdir -p "$out"; out="$(realpath "$out")"
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/plylab-rich-storage.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$root"
export CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0
python3 scripts/verify_current_identity.py > "$out/registry-identity.json"
python3 -m venv "$work/venv"
"$work/venv/bin/pip" install --require-hashes -r scripts/oracle-requirements.txt
python3 - <<'PY'
import hashlib,json,pathlib
for f in json.load(open('fixtures/upstream-admitted-fixtures.json'))['fixtures']:
 p=pathlib.Path(f['local_path']); b=p.read_bytes()
 assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['source_sha256']
PY
cargo +1.97.1 fmt --manifest-path consumers/current-native/Cargo.toml --check
cargo +1.97.1 clippy --locked --manifest-path consumers/current-native/Cargo.toml --bin rich-storage-roundtrip -- -D warnings
cargo +1.97.1 build --locked --manifest-path consumers/current-native/Cargo.toml --bin rich-storage-roundtrip
mkdir "$work/databases"
"$CARGO_TARGET_DIR/debug/rich-storage-roundtrip" fixtures/imported/pgnvault "$work/databases" > "$out/native.json"
"$work/venv/bin/python" scripts/rich_storage_oracle.py fixtures/imported/pgnvault "$work/databases" > "$out/oracle.json"
for f in "$work/databases/"*.pgn; do cp "$f" "$out/"; done
(cd "$out" && sha256sum *.json *.pgn > SHA256SUMS)
