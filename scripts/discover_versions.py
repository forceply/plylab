#!/usr/bin/env python3
"""Read-only public version discovery: proposes observations, not source imports or pins."""
import argparse, datetime, json, pathlib, re
from verify_manifest import fetch, rust_url
ROOT=pathlib.Path(__file__).resolve().parents[1]

def version_tuple(x):
    if not re.fullmatch(r'\d+\.\d+\.\d+',x):return None
    return tuple(map(int,x.split('.')))
def discover(row):
    e,n,old=row['ecosystem'],row['name'],row['version']
    if e=='rust':
        if not re.fullmatch(r'[a-z][a-z0-9-]{3,63}',n):raise ValueError('unsupported package name')
        rows=[json.loads(x) for x in fetch(rust_url(n)).splitlines()]
        stable=[x for x in rows if not x['yanked'] and version_tuple(x['vers']) is not None]
        x=max(stable,key=lambda y:version_tuple(y['vers']));v=x['vers'];candidate={'version':v,'registry_sha256':x['cksum'],'rust_version':x.get('rust_version'),'dependencies':[{'name':d['name'],'requirement':d['req'],'optional':d['optional']} for d in x['deps'] if d['kind']=='normal']}
    elif e=='npm':
        if not re.fullmatch(r'[a-z][a-z0-9.-]{3,63}',n):raise ValueError('unsupported package name')
        x=json.loads(fetch(f'https://registry.npmjs.org/{n}/latest'));v=x['version'];candidate={'version':v,'registry_integrity':x['dist']['integrity'],'archive_url':x['dist']['tarball'],'native_version':x.get('nativeVersion'),'license_metadata':x.get('license'),'dependencies':x.get('dependencies',{}),'peer_dependencies':x.get('peerDependencies',{})}
    else:raise ValueError('unsupported registry')
    return {'ecosystem':e,'name':n,'previous_observed':old,'candidate':candidate,'status':'unchanged_observation' if v==old else 'requires_review_and_exact_archive_admission','note':'Metadata only; exact source/archive/license/lock and semantic/performance contract require separate admission; no source read or dependency edit.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    observed=json.loads((ROOT/'manifests/registry-observed-2026-12-29.json').read_text())['packages'];watch=json.loads((ROOT/'manifests/competitor-observation.json').read_text())['watch'];rows=[]
    for row in observed+watch:
        try:rows.append(discover(row))
        except Exception as err:rows.append({'ecosystem':row['ecosystem'],'name':row['name'],'previous_observed':row['version'],'status':'observation_unavailable','error':str(err)[:240]})
    data={'schema_version':1,'discovered_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'read_only_proposed_metadata_not_qualification','rows':rows};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(data,indent=2)+'\n');print(f'{len(rows)} public package discovery observations; no dependency or source updated')
if __name__=='__main__':main()
