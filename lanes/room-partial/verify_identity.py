"""Assert immutable fixture/locks and actual registry bytes independently."""
import base64
import hashlib
import json
from pathlib import Path
import tomllib
import urllib.request
lane=Path(__file__).resolve().parent
repo=lane.parent.parent
manifest=json.loads((lane/"fixture-manifest.json").read_text())
data=(lane/manifest["path"]).read_bytes()
assert len(data)==manifest["bytes"] and hashlib.sha256(data).hexdigest()==manifest["sha256"]
assert manifest["license"]=="MIT"
packages=json.loads((repo/"manifests/registry-current-2026-12-29.json").read_text())["packages"]
p={x["ecosystem"]:x for x in packages if x["name"]=="plyresults"}
rust=tomllib.loads((lane/"native/Cargo.lock").read_text())["package"]
for dep in rust:
    if dep["name"]!="plylab-room-native":
        assert dep["source"]=="registry+https://github.com/rust-lang/crates.io-index"
r=[x for x in rust if x["name"]=="plyresults"]
assert len(r)==1 and r[0]["version"]==p["rust"]["version"] and r[0]["checksum"]==p["rust"]["sha256"]
js=json.loads((lane/"js/package-lock.json").read_text())["packages"]
assert set(js)=={"","node_modules/plyresults"}
j=js["node_modules/plyresults"]
assert (j["version"],j["integrity"],j["resolved"])==(p["npm"]["version"],p["npm"]["integrity"],p["npm"]["archive_url"])
urls={"rust":"https://static.crates.io/crates/plyresults/plyresults-0.2.1.crate","npm":"https://registry.npmjs.org/plyresults/-/plyresults-0.2.1.tgz"}
for k, x in p.items():
    assert x["archive_url"]==urls[k] and x["version"]=="0.2.1"
    with urllib.request.urlopen(urls[k], timeout=60) as response:
        raw=response.read(x["bytes"]+1)
    assert len(raw)==x["bytes"] and hashlib.sha256(raw).hexdigest()==x["sha256"]
    if k=="npm":
        assert "sha512-"+base64.b64encode(hashlib.sha512(raw).digest()).decode()==j["integrity"]
print(json.dumps({"fixture_sha256":manifest["sha256"],"actual_registry_archives":{k:x["sha256"] for k,x in p.items()},"all_exact_locks":True}))
