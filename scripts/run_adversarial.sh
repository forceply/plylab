#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
receipt="$1"
mode="${2:-smoke}"
[[ "$mode" == smoke || "$mode" == extended ]]
test ! -e "$receipt"
mkdir -p "$receipt"
receipt="$(realpath "$receipt")"
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/plylab-adversarial-work.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$root"
export CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0
{
  git rev-parse HEAD
  uname -a
  rustc +1.97.1 -vV
  node --version
  python3 --version
  lscpu
} > "$receipt/environment.txt"
python3 - <<'PY'
import json,tomllib,hashlib,pathlib
root=pathlib.Path(".")
f=json.load(open("fixtures/adversarial-qualification.json"))
for v in f["fixtures"]:
    b=(root/v["path"]).read_bytes()
    assert len(b)==v["bytes"] and hashlib.sha256(b).hexdigest()==v["sha256"],v
cohort=json.load(open("manifests/registry-current-2026-12-29.json"))["packages"]
lock=tomllib.load(open("consumers/adversarial-native/Cargo.lock","rb"))["package"]
for a in lock:
    rows=[b for b in cohort if b["ecosystem"]=="rust" and b["name"]==a["name"]]
    if rows:
        assert len(rows)==1 and a["version"]==rows[0]["version"] and a["checksum"]==rows[0]["sha256"],a
        assert a["source"]=="registry+https://github.com/rust-lang/crates.io-index"
    elif a["name"]!="plylab-adversarial-native":
        assert a["source"]=="registry+https://github.com/rust-lang/crates.io-index",a
for name in ("gigachess","chessdb","chessdb-exec","pgnvault-core","pgnvault-driver"):
    assert len([a for a in lock if a["name"]==name])==1,name
PY
python3 scripts/verify_current_identity.py > "$receipt/current-identity.json"
python3 -m venv "$work/venv"
py="$work/venv/bin/python"
"$work/venv/bin/pip" install --disable-pip-version-check --require-hashes -r scripts/oracle-requirements.txt
"$py" -c 'import chess; assert chess.__version__=="1.11.2"'
args=()
if [[ "$mode" == extended ]]; then args+=(--extended); fi
"$py" scripts/adversarial_oracle.py generate "$receipt/rules.json" "${args[@]}"
cargo +1.97.1 fmt --manifest-path consumers/adversarial-native/Cargo.toml --check
cargo +1.97.1 clippy --locked --manifest-path consumers/adversarial-native/Cargo.toml -- -D warnings
cargo +1.97.1 build --release --locked --manifest-path consumers/adversarial-native/Cargo.toml
cargo +1.97.1 fmt --manifest-path consumers/current-native/Cargo.toml --check
cargo +1.97.1 clippy --locked --manifest-path consumers/current-native/Cargo.toml --bin query-differential -- -D warnings
cargo +1.97.1 build --locked --manifest-path consumers/current-native/Cargo.toml --bin query-differential
tool="$CARGO_TARGET_DIR/release/plylab-adversarial-native"
"$tool" rules "$receipt/rules.json" > "$receipt/rules-native.json"
"$tool" negative > "$receipt/native-negative.json"
"$py" scripts/adversarial_oracle.py rules "$receipt/rules.json" "$receipt/rules-native.json" > "$receipt/rules-oracle.json"
for name in native-parity.pgn checked-export-rich.pgn; do
  "$tool" pgn "fixtures/imported/pgnvault/$name" "$receipt/$name" > "$receipt/$name.json"
done
(cd consumers/current-js && npm ci --ignore-scripts --no-audit --no-fund)
js_args=()
if [[ "$mode" == extended ]]; then js_args+=(--timing); fi
node consumers/current-js/check-adversarial.mjs "$root" "$receipt" "${js_args[@]}" > "$receipt/js-receipt.json"
for name in native-parity.pgn checked-export-rich.pgn; do
  "$py" scripts/adversarial_oracle.py pgn "fixtures/imported/pgnvault/$name" "$receipt/$name" "$receipt/$name.wasm.pgn" > "$receipt/$name.oracle.json"
  "$py" scripts/adversarial_oracle.py attachments "$name" "$receipt/$name.json" "$receipt/$name.wasm.json" > "$receipt/$name.attachments.json"
done
"$py" scripts/adversarial_oracle.py negative-control "$receipt/rules.json" "$receipt/rules-native.json" "$receipt/native-parity.pgn.json" "$receipt/native-parity.pgn.wasm.json" > "$receipt/negative-control.json"
mkdir "$work/query"
query_args=()
oracle_args=()
if [[ "$mode" == extended ]]; then
  revision=4a0d935680980ef135db089d7292bac18f76b1ca
  git init -q "$work/scid"
  git -C "$work/scid" fetch --depth=1 https://github.com/benini/scid.git "$revision"
  git -C "$work/scid" checkout --detach FETCH_HEAD
  test "$(git -C "$work/scid" rev-parse HEAD)" = "$revision"
  printf '%s\n' "$revision" > "$receipt/official-scid-revision.txt"
  cmake -S "$work/scid" -B "$work/scid-build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INTERPROCEDURAL_OPTIMIZATION_RELEASE=OFF
  cmake --build "$work/scid-build" --target scid --parallel 2
  oracle="$work/scid-build/scid"
  sha256sum "$oracle" > "$receipt/official-scid-executable.sha256"
  "$oracle" scripts/adversarial-scid-oracle.tcl create "$root/fixtures/cases/adversarial-query-001.pgn" "$work/official.si4" > "$receipt/official-scid-create.txt"
  "$oracle" scripts/adversarial-scid-oracle.tcl export "$work/official.si4" "$receipt/official-scid-export.pgn" > "$receipt/official-scid-export.txt"
  sha256sum "$work/official."{si4,sn4,sg4} > "$receipt/official-scid-source.sha256"
  query_args+=("$work/official.si4")
  oracle_args+=(--official "$receipt/official-scid-export.pgn")
fi
"$CARGO_TARGET_DIR/debug/query-differential" fixtures/cases/adversarial-query-001.pgn "$work/query" "${query_args[@]}" > "$receipt/query-native.json"
"$py" scripts/adversarial_oracle.py queries fixtures/cases/adversarial-query-001.pgn "$receipt/query-native.json" "${oracle_args[@]}" > "$receipt/query-oracle.json"
# Additional independent missing-fact and query error lane, same compiled binary.
python3 - <<'PYFACT'
import json,hashlib,pathlib
f=json.load(open("fixtures/query-facts-qualification.json"));b=pathlib.Path(f["path"]).read_bytes()
assert len(b)==f["bytes"] and hashlib.sha256(b).hexdigest()==f["sha256"]
PYFACT
mkdir "$work/query-facts"
"$CARGO_TARGET_DIR/debug/query-differential" fixtures/cases/query-missing-facts-001.pgn "$work/query-facts" --facts > "$receipt/query-facts-native.json"
"$py" scripts/query_facts_oracle.py fixtures/cases/query-missing-facts-001.pgn "$receipt/query-facts-native.json" > "$receipt/query-facts-oracle.json"

if [[ "$mode" == extended ]]; then
  # Official Scid also reopens the independently produced ScidVault archive.
  "$oracle" scripts/adversarial-scid-oracle.tcl export "$work/query/native-scid/database.si4" "$receipt/native-scid-reopened.pgn" > "$receipt/native-scid-reopened.txt"
  "$py" scripts/adversarial_oracle.py pgn fixtures/cases/adversarial-query-001.pgn "$receipt/official-scid-export.pgn" "$receipt/native-scid-reopened.pgn" > "$receipt/official-scid-roundtrip.json"
  "$tool" timing "$receipt/rules.json" > "$receipt/timing-rust.json"
  "$py" scripts/adversarial_oracle.py timing "$receipt/rules.json" > "$receipt/timing-python.json"
  "$py" scripts/adversarial_oracle.py verify-timing "$receipt/timing-rust.json" "$receipt/timing-js.json" "$receipt/timing-python.json" > "$receipt/timing-comparison.json"
fi
(cd "$receipt" && sha256sum *.json *.txt *.pgn > SHA256SUMS)
printf 'PASS %s\n' "$mode" > "$receipt/result.txt"
