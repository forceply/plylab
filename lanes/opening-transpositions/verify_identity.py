"""Bind derived oracle artifacts and every ForcePly lock identity to immutable registry bytes."""
import hashlib,json,pathlib,tomllib,urllib.request,sys
lane=pathlib.Path(__file__).resolve().parent
repo=lane.parent.parent
manifest=json.loads((lane/"manifest.json").read_text())
derived=pathlib.Path(sys.argv[1])
for name,entry in manifest["derived"].items():
    raw=(derived/name).read_bytes()
    assert len(raw)==entry["bytes"] and hashlib.sha256(raw).hexdigest()==entry["sha256"],name
current={p["name"]:p for p in json.loads((repo/"manifests/registry-current-2026-12-29.json").read_text())["packages"] if p["ecosystem"]=="rust"}
packages=tomllib.loads((lane/"native/Cargo.lock").read_text())["package"]
seen={}
for p in packages:
    name=p["name"]
    if name=="plylab-opening-transpositions":continue
    assert p["source"]=="registry+https://github.com/rust-lang/crates.io-index"
    if name not in current:
        assert not name.startswith(("plybyte","pgnvault","gigachess","chessdb","scidvault","cbvault","plyresults")),name
        continue
    assert name not in seen
    c=current[name]
    assert p["version"]==c["version"] and p["checksum"]==c["sha256"]
    url=f"https://static.crates.io/crates/{name}/{name}-{p['version']}.crate"
    assert c["archive_url"]==url
    with urllib.request.urlopen(url,timeout=60) as response:raw=response.read(c["bytes"]+1)
    assert len(raw)==c["bytes"] and hashlib.sha256(raw).hexdigest()==p["checksum"]
    seen[name]={"version":p["version"],"sha256":p["checksum"]}
assert set(seen)=={"gigachess","chessdb","chessdb-exec","pgnvault-core","pgnvault-driver","plybyte","plybyte-core","plybyte-index","plybyte-native","plybyte-heed3","plybyte-lmdb-sys","scidvault"}
print(json.dumps({"registry":seen,"derived":manifest["derived"],"source_revision":manifest["source_revision"]}))
