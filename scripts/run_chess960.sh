#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
receipt="$1"
test ! -e "$receipt"
mkdir -p "$receipt"
receipt="$(realpath "$receipt")"
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/plylab-chess960-work.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$root"
export CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0
{ git rev-parse HEAD; uname -a; rustc +1.97.1 -vV; node --version; python3 --version; lscpu; } > "$receipt/environment.txt"
python3 scripts/verify_current_identity.py > "$receipt/current-identity.json"
python3 - <<'PY'
import json,tomllib
cohort=json.load(open("manifests/registry-current-2026-12-29.json"))["packages"]
lock=tomllib.load(open("consumers/adversarial-native/Cargo.lock","rb"))["package"]
for a in lock:
    rows=[b for b in cohort if b["ecosystem"]=="rust" and b["name"]==a["name"]]
    if rows:
        assert len(rows)==1 and a["version"]==rows[0]["version"] and a["checksum"]==rows[0]["sha256"],a
    if a["name"]!="plylab-adversarial-native":
        assert a["source"]=="registry+https://github.com/rust-lang/crates.io-index",a
for name in ("gigachess","chessdb","chessdb-exec","pgnvault-core","pgnvault-driver"):
    assert len([a for a in lock if a["name"]==name])==1,name
PY
python3 -m venv "$work/venv"
py="$work/venv/bin/python"
"$work/venv/bin/pip" install --disable-pip-version-check --require-hashes -r scripts/oracle-requirements.txt
"$py" -c 'import chess; assert chess.__version__=="1.11.2"'
"$py" scripts/chess960_oracle.py generate "$receipt" > "$receipt/generation.json"
cargo +1.97.1 fmt --manifest-path consumers/adversarial-native/Cargo.toml --check
cargo +1.97.1 clippy --locked --manifest-path consumers/adversarial-native/Cargo.toml -- -D warnings
cargo +1.97.1 build --release --locked --manifest-path consumers/adversarial-native/Cargo.toml
tool="$CARGO_TARGET_DIR/release/plylab-adversarial-native"
"$tool" rules "$receipt/rules.json" > "$receipt/rules-native.json"
"$tool" pgn "$receipt/castles.pgn" "$receipt/castles-native.pgn" > "$receipt/castles-native.json"
(cd consumers/current-js && npm ci --ignore-scripts --no-audit --no-fund)
node consumers/current-js/check-chess960.mjs "$receipt" > "$receipt/js-result.json"
"$py" scripts/chess960_oracle.py verify "$receipt" > "$receipt/oracle.json"
(cd "$receipt" && sha256sum -- *.json *.pgn environment.txt > SHA256SUMS)
cat "$receipt/generation.json" "$receipt/js-result.json"
