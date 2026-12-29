#!/usr/bin/env python3
"""Verify a registry-only cohort lock against admitted archive identity rows."""
import argparse,hashlib,json,pathlib,tomllib,collections
from verify_manifest import validate

def verify(manifest,lock):
    d=json.loads(manifest.read_text());validate(d);pkgs=tomllib.loads(lock.read_text())['package'];local=[p for p in pkgs if 'source' not in p]
    consumer=d.get('consumer_name','plylab-previous-native-consumer')
    if consumer not in ('plylab-previous-native-consumer','plylab-current-native-consumer') or len(local)!=1 or local[0]['name']!=consumer:raise ValueError('Unexpected non-registry package in clean consumer lock')
    forceply=lambda n:n.startswith(('gigachess','chessdb','pgnvault','cbvault','scidvault','plybyte','plyresults'))
    actual={};all_versions=collections.defaultdict(list)
    for p in pkgs:
        if p in local:continue
        if p.get('source')!='registry+https://github.com/rust-lang/crates.io-index' or not p.get('checksum'):raise ValueError(f'Non-crates.io or unverified package {p["name"]}')
        all_versions[p['name']].append(p['version'])
        if forceply(p['name']):
            if p['name'] in actual:raise ValueError(f'Duplicate nominal ForcePly identity {p["name"]}')
            actual[p['name']]={'version':p['version'],'sha256':p['checksum']}
    expected={p['name']:{'version':p['version'],'sha256':p['sha256']} for p in d['packages'] if p['ecosystem']=='rust'}
    if actual!=expected:raise ValueError(f'ForcePly lock mismatch: {actual!r} != {expected!r}')
    return {'schema_version':1,'cohort':d['cohort_id'],'registry_only':True,'forceply_nominal_duplicates':False,'external_duplicate_versions':{n:v for n,v in all_versions.items() if len(v)>1},'forceply_identities':actual,'lock_sha256':hashlib.sha256(lock.read_bytes()).hexdigest(),'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=pathlib.Path);p.add_argument('lock',type=pathlib.Path);a=p.parse_args();print(json.dumps(verify(a.manifest,a.lock),indent=2))
if __name__=='__main__':main()
