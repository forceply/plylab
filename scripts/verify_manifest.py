#!/usr/bin/env python3
"""Validate an observed public package manifest and optionally downloaded registry archives.

Observation does not certify compatible dependency graphs or package behavior. No auth,
package installation, builds, publication or private repositories are used by this scaffold.
"""
import argparse, base64, hashlib, io, json, re, tarfile, tomllib, urllib.request
from pathlib import Path
MAX_BYTES = 32 * 1024 * 1024
UA = 'PlyLab public artifact identity verification (https://github.com/forceply/plylab)'

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f'Artifact exceeds bootstrap byte budget: {url}')
    return data

def sha(data): return hashlib.sha256(data).hexdigest()
def sri(data): return 'sha512-' + base64.b64encode(hashlib.sha512(data).digest()).decode()
def rust_url(name): return f'https://index.crates.io/{name[:2]}/{name[2:4]}/{name}'
def rust_archive(name, ver): return f'https://static.crates.io/crates/{name}/{name}-{ver}.crate'
def npm_meta(name, ver): return f'https://registry.npmjs.org/{name}/{ver}'
def npm_archive(name, ver): return f'https://registry.npmjs.org/{name}/-/{name}-{ver}.tgz'

def package_metadata(a, path):
    info = a.getmember(path)
    if not info.isfile() or info.size > 1024 * 1024:
        raise ValueError('Package metadata not a bounded regular file')
    return a.extractfile(info).read()

def observe(ecosystem, name, version):
    if ecosystem == 'rust':
        rows = [json.loads(x) for x in fetch(rust_url(name)).splitlines()]
        row = next((x for x in rows if x['vers'] == version), None)
        if not row or row['yanked']:
            raise ValueError(f'Absent or yanked Rust package {name} {version}')
        data = fetch(rust_archive(name, version))
        if sha(data) != row['cksum']: raise ValueError('Rust artifact checksum mismatch')
        with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as a:
            prefix=f'{name}-{version}/'
            pkg=tomllib.loads(package_metadata(a,prefix+'Cargo.toml').decode())['package']
            vcs=json.loads(package_metadata(a,prefix+'.cargo_vcs_info.json'))['git']
            if vcs.get('dirty',False): raise ValueError('Dirty Rust package VCS identity')
            if pkg['name']!=name or pkg['version']!=version: raise ValueError('Rust package identity mismatch')
        return {'ecosystem':ecosystem,'name':name,'version':version,'sha256':sha(data),'archive_url':rust_archive(name,version),'bytes':len(data),'license':pkg.get('license'),'source_revision':vcs['sha1'],'rust_version':row.get('rust_version'),'forceply_dependencies':sorted([{'name':d['name'],'requirement':d['req'],'optional':d['optional']} for d in row['deps'] if d['kind']=='normal' and d['name'].startswith(('gigachess','chessdb','pgnvault','cbvault','scidvault','plybyte','plyresults'))],key=lambda d:d['name'])}
    row=json.loads(fetch(npm_meta(name,version)))
    if row['name']!=name or row['version']!=version or row['dist']['tarball']!=npm_archive(name,version): raise ValueError('npm metadata identity mismatch')
    data=fetch(npm_archive(name,version))
    if sri(data)!=row['dist']['integrity'] or hashlib.sha1(data).hexdigest()!=row['dist']['shasum']:raise ValueError('npm registry integrity mismatch')
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as a:
        pkg=json.loads(package_metadata(a,'package/package.json'))
    if pkg['name']!=name or pkg['version']!=version:raise ValueError('npm archive identity mismatch')
    return {'ecosystem':'npm','name':name,'version':version,'sha256':sha(data),'integrity':sri(data),'archive_url':npm_archive(name,version),'bytes':len(data),'license':pkg.get('license'),'source_revision':row.get('gitHead'),'native_version':pkg.get('nativeVersion'),'forceply_dependencies':{section:{k:v for k,v in pkg.get(section,{}).items() if k.startswith(('gigachess','gigaboard','pgnvault','plyresults'))} for section in ('dependencies','peerDependencies','optionalDependencies')}}

def validate(d):
    if d['schema_version']!=1 or d['status']!='observed_not_qualified' or d['compatibility_claim'] is not False: raise ValueError('Bootstrap observation cannot claim compatibility')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',d['observed_date']):raise ValueError('Invalid observation date')
    keys=set()
    for row in d['packages']:
        n,v,e=row['name'],row['version'],row['ecosystem'];k=(e,n,v)
        if k in keys or e not in ('rust','npm') or not re.fullmatch(r'[a-z][a-z0-9-]{3,63}',n) or not re.fullmatch(r'\d+\.\d+\.\d+',v):raise ValueError(f'Invalid/duplicate package identity: {k}')
        keys.add(k)
        if not re.fullmatch('[0-9a-f]{64}',row['sha256']) or not 0<row['bytes']<=MAX_BYTES or not row['license']:raise ValueError(f'Invalid artifact metadata: {k}')
        expected=rust_archive(n,v) if e=='rust' else npm_archive(n,v)
        if row['archive_url']!=expected:raise ValueError('Noncanonical archive URL')
        rev=row['source_revision']
        if e=='rust' or rev is not None:
            if not re.fullmatch('[0-9a-f]{40}',rev or ''):raise ValueError('Invalid VCS identity')
        if e=='npm' and not re.fullmatch(r'sha512-[A-Za-z0-9+/]{86}==',row['integrity']):raise ValueError('Invalid npm SRI')
    if not keys:raise ValueError('Empty package inventory')
    return keys

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--registry',action='store_true');a=p.parse_args();data=json.loads(a.manifest.read_text());keys=validate(data)
    if a.registry:
        for expected in data['packages']:
            actual=observe(expected['ecosystem'],expected['name'],expected['version'])
            if actual!=expected:raise ValueError(f'Published artifact/metadata differs: {expected["name"]} {expected["version"]}')
            print(f'Verified {actual["ecosystem"]} {actual["name"]} {actual["version"]} {actual["sha256"]}')
    print(f'{len(keys)} package observation rows validated; compatibility is NOT qualified by this check')
if __name__=='__main__':main()
