#!/usr/bin/env python3
"""Verify admitted small fixture and expected output digests before execution."""
import hashlib,json,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[1]
def validate(root=ROOT):
    d=json.loads((root/'fixtures/catalog.json').read_text());assert d['schema_version']==1;seen=set();hashes=set()
    for x in d['fixtures']:
        if x['id'] in seen or x['status']!='admitted-authored' or x['license']!='MIT' or not x['origin'] or not x['owner_layers'] or not x['expected_contract']:raise ValueError('Missing or duplicate admitted authored fixture metadata')
        seen.add(x['id'])
        for role in ('source','expected'):
            original=root/x[f'{role}_path'];p=original.resolve();allowed=(root/'fixtures/cases').resolve()
            if allowed not in p.parents or original.is_symlink() or p.stat().st_size>1024*1024:raise ValueError('Small fixture path/size outside permitted root')
            h=hashlib.sha256(p.read_bytes()).hexdigest()
            if h!=x[f'{role}_sha256']:raise ValueError('Fixture or expected output checksum mismatch')
            if role=='source':
                if h in hashes:raise ValueError('Duplicate embedded source bytes; catalog must use one shared case')
                hashes.add(h)
        e=json.loads((root/x['expected_path']).read_text())
        if e['case_id']!=x['id'] or e['source_sha256']!=x['source_sha256']:raise ValueError('Expected output not bound to source')
    upstream=json.loads((root/'fixtures/upstream-admitted-fixtures.json').read_text())
    if upstream['status']!='source_admission_only_separate_from_fixture_qualification':raise ValueError('Upstream source admission cannot prove expected behavior')
    for x in upstream['fixtures']:
        p0=root/x['local_path'];p=p0.resolve()
        if (root/'fixtures/imported').resolve() not in p.parents or p0.is_symlink() or x['id'] in seen or x['status']!='admitted-source-not-qualified' or x['expected_status']!='unqualified-pending-independent-expectations' or x['license']!='MIT':raise ValueError('Invalid imported fixture status/path/provenance')
        raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();blob=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
        if len(raw)!=x['bytes'] or h!=x['source_sha256'] or blob!=x['git_blob_sha1'] or h in hashes:raise ValueError('Imported fixture integrity or duplicate failure')
        hashes.add(h)
    for p in (root/'fixtures/inventory').glob('*.json'):
        inv=json.loads(p.read_text());assert inv['status']=='candidate_inventory_not_admitted' and inv['visibility']=='public' and re.fullmatch('[0-9a-f]{40}',inv['source_revision'])
        for x in inv['entries']:assert x['status']=='candidate_requires_file_license_and_semantic_review' and re.fullmatch('[0-9a-f]{40}',x['git_blob_sha1'])
    print(f'{len(seen)} admitted small exact fixture(s); public inventory metadata separate from admission')
if __name__=='__main__':validate()
