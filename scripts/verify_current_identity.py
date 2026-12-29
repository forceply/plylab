#!/usr/bin/env python3
"""Verify exact current fixture bytes and every installed forceply npm lock identity."""
import hashlib,json,pathlib,sys
from verify_cohort_lock import verify
if not __debug__:raise RuntimeError("Assertions disabled")
root=pathlib.Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 d=json.loads((root/'fixtures/current-synthetic-fixtures.json').read_text())
 for group in ('cbvault','plyresults'):
  for row in d[group]['files']:
   p=root/row['path'];assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root/'fixtures/imported')
   assert p.stat().st_size==row['bytes'] and digest(p)==row['sha256'],row['path']
 m=root/'manifests/registry-current-2026-12-29.json';x=json.loads(m.read_text());expected={p['name']:p for p in x['packages'] if p['ecosystem']=='npm'}
 lock=root/'consumers/current-js/package-lock.json';l=json.loads(lock.read_text())['packages'];actual={}
 for p,r in l.items():
  if not p:continue
  name=p.split('node_modules/')[-1]
  if name in expected:
   assert name not in actual,'duplicate nominal npm identity'
   e=expected[name];assert (r['version'],r['integrity'],r['resolved'])==(e['version'],e['integrity'],e['archive_url']),name
   actual[name]={'version':r['version'],'integrity':r['integrity']}
 assert set(actual)==set(expected)
 return {'rust':verify(root/'manifests/cohorts/current-native-2026-12-29.json',root/'consumers/current-native/Cargo.lock'),'npm':actual,'npm_lock_sha256':digest(lock),'fixtures_sha256':digest(root/'fixtures/current-synthetic-fixtures.json'),'registry_manifest_sha256':digest(m)}
if __name__=='__main__': print(json.dumps(check(),indent=2))
