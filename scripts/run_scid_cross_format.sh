#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
receipt="$1"; test ! -e "$receipt"; mkdir -p "$receipt"; receipt="$(realpath "$receipt")"
work="$(mktemp -d "${RUNNER_TEMP:-/tmp}/plylab-scid-cross-format-work.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
cd "$root"
export CARGO_TARGET_DIR="$work/target" CARGO_BUILD_JOBS=2 CARGO_INCREMENTAL=0
{ git rev-parse HEAD; uname -a; rustc +1.97.1 -vV; python3 --version; lscpu; } > "$receipt/environment.txt"
python3 scripts/verify_current_identity.py > "$receipt/current-identity.json"
python3 - <<'PY'
import json,tomllib
cohort=json.load(open("manifests/registry-current-2026-12-29.json"))["packages"]
lock=tomllib.load(open("consumers/current-native/Cargo.lock","rb"))["package"]
for name in ("gigachess","chessdb","chessdb-exec","scidvault"):
    a=[x for x in lock if x["name"]==name];b=[x for x in cohort if x["ecosystem"]=="rust" and x["name"]==name]
    assert len(a)==len(b)==1 and a[0]["version"]==b[0]["version"] and a[0]["checksum"]==b[0]["sha256"] and a[0]["source"]=="registry+https://github.com/rust-lang/crates.io-index",name
assert next(x for x in lock if x["name"]=="scidvault")["version"]=="0.3.1"
PY
python3 -m venv "$work/venv"
py="$work/venv/bin/python"
"$work/venv/bin/pip" install --disable-pip-version-check --require-hashes -r scripts/oracle-requirements.txt
"$py" -c 'import chess; assert chess.__version__=="1.11.2"'
"$py" scripts/scid_cross_format.py generate "$receipt" > "$receipt/generation.json"
revision=4a0d935680980ef135db089d7292bac18f76b1ca
git init -q "$work/scid"
git -C "$work/scid" fetch --depth=1 https://github.com/benini/scid.git "$revision"
git -C "$work/scid" checkout --detach FETCH_HEAD
test "$(git -C "$work/scid" rev-parse HEAD)" = "$revision"
printf '%s\n' "$revision" > "$receipt/official-scid-revision.txt"
cmake -S "$work/scid" -B "$work/scid-build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INTERPROCEDURAL_OPTIMIZATION_RELEASE=OFF
cmake --build "$work/scid-build" --target scid --parallel 2
oracle="$work/scid-build/scid"
sha256sum "$oracle" | sed 's| .*/|  |' > "$receipt/official-scid-executable.sha256"
for n in 4 5; do
 "$oracle" scripts/scid_cross_format_oracle.tcl create "SCID$n" "$receipt/source.pgn" "$work/official.si$n" > "$receipt/official-si$n-create.txt"
 "$oracle" scripts/scid_cross_format_oracle.tcl export "SCID$n" "$work/official.si$n" "$receipt/official-si$n.pgn" > "$receipt/official-si$n-export.txt"
 (cd "$work"; sha256sum "official.si$n" "official.sn$n" "official.sg$n") > "$receipt/official-si$n-source.sha256"
done
cargo +1.97.1 fmt --manifest-path consumers/current-native/Cargo.toml --check
cargo +1.97.1 clippy --locked --manifest-path consumers/current-native/Cargo.toml --bin scid_cross_format -- -D warnings
cargo +1.97.1 build --release --locked --manifest-path consumers/current-native/Cargo.toml --bin scid_cross_format
"$CARGO_TARGET_DIR/release/scid_cross_format" "$work/official.si4" "$work/official.si5" > "$receipt/native.json"
"$py" scripts/scid_cross_format.py verify "$receipt" > "$receipt/oracle.json"
(cd "$receipt"; sha256sum -- *.json *.pgn *.txt *.sha256 > SHA256SUMS)
cat "$receipt/generation.json" "$receipt/oracle.json"
