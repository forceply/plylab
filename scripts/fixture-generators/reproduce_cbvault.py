#!/usr/bin/env python3
"""Reproduce admitted synthetic CBH/2CBH bytes outside the published consumer graph."""
import pathlib,tempfile,subprocess,hashlib,json,urllib.request,shutil,sys
root=pathlib.Path(__file__).resolve().parents[2]
d=json.loads((root/'fixtures/current-synthetic-fixtures.json').read_text())['cbvault']
with tempfile.TemporaryDirectory() as tmp:
 p=pathlib.Path(tmp);g=p/'generator';g.mkdir();dest=p/'generated'
 for name in ['classic','modern']:(dest/name).mkdir(parents=True,exist_ok=True)
 for src in d['source_paths']:
  f=g/src['path'];f.parent.mkdir(parents=True,exist_ok=True)
  url=f"https://raw.githubusercontent.com/{d['repository']}/{d['revision']}/crates/cbvault-fixtures/{src['path']}"
  b=urllib.request.urlopen(url,timeout=30).read(256*1024);assert hashlib.sha256(b).hexdigest()==src['sha256'];f.write_bytes(b)
 for original,target in [('cbvault-tiny-main.rs','src/main.rs'),('cbvault-tiny-Cargo.toml','Cargo.toml'),('cbvault-tiny-Cargo.lock','Cargo.lock')]:
  shutil.copy(root/'scripts/fixture-generators'/original,g/target)
 subprocess.run(['cargo','+1.97.1','run','--locked','--',str(dest)],cwd=g,check=True,timeout=180)
 expected={str(pathlib.Path(x['path']).relative_to('fixtures/imported/cbvault')):x['sha256'] for x in d['files'] if '/classic/' in x['path'] or '/modern/' in x['path']}
 actual={str(f.relative_to(dest)):hashlib.sha256(f.read_bytes()).hexdigest() for f in dest.rglob('*') if f.is_file()}
 assert actual==expected,'generated fixture bytes changed'
 print('PASS: independent fixture writer reproduced all small native source files')
