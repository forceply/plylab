#!/usr/bin/env python3
"""Only immutable MIT-admitted fixture generator files; no CBVault implementation reuse."""
import pathlib, tempfile, subprocess, hashlib, json, urllib.request, shutil, sys
root=pathlib.Path(__file__).resolve().parents[2]
source=json.loads((root/'fixtures/current-synthetic-fixtures.json').read_text())['cbvault']
dest=pathlib.Path(sys.argv[1]).resolve()
mode=sys.argv[2] if len(sys.argv)>2 else 'multi'
assert mode in ('multi','rich')
assert not dest.exists()
with tempfile.TemporaryDirectory() as tmp:
    g=pathlib.Path(tmp)
    for src in source['source_paths']:
        f=g/src['path']; f.parent.mkdir(parents=True,exist_ok=True)
        url=f"https://raw.githubusercontent.com/{source['repository']}/{source['revision']}/crates/cbvault-fixtures/{src['path']}"
        b=urllib.request.urlopen(url,timeout=30).read(256*1024)
        assert hashlib.sha256(b).hexdigest()==src['sha256']; f.write_bytes(b)
    for original,target in [(f'cbvault-{mode}-main.rs','src/main.rs'),('cbvault-tiny-Cargo.toml','Cargo.toml'),('cbvault-tiny-Cargo.lock','Cargo.lock')]:
        shutil.copy(root/'scripts/fixture-generators'/original,g/target)
    subprocess.run(['cargo','+1.97.1','run','--locked','--',str(dest)],cwd=g,check=True,timeout=180)
print(json.dumps({str(f.relative_to(dest)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(dest.rglob('*')) if f.is_file()}))
