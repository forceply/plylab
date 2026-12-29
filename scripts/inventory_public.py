#!/usr/bin/env python3
"""Reproducibly refresh *candidate-only* public tree path metadata at exact revisions.

No file/source-content retrieval. No automatic admission or source copying. The reference
manifest must use a 40-hex commit and a public repository. Output is a proposed inventory
outside the tracked repository for review; no automated current pin change.
"""
import argparse, collections, json, pathlib, re, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]

def classify(path):
    lower=path.lower();parts=lower.split('/')
    if any(x in lower for x in ('room1','room-1','restricted','private-corp','cleanroom','clean-room','proprietary','credentials','secrets','comparator-source')):return None
    relevant=(any(x in parts for x in ('tests','test','fixtures','testdata','test-data','golden','conformance','benchmarks','benches')) or re.search(r'(^|/)(test_|check_|verify_|qualify_)[^/]+\.(rs|py|js|mjs|ts|tsx|sh)$',lower) or re.search(r'\.(test|spec)\.(js|jsx|ts|tsx|mjs)$',lower))
    if not relevant:return None
    if any(x in parts for x in ('vendor','upstream','third-party','third_party')):return 'third-party file-level admission required (not copied)'
    if any(x in parts for x in ('evidence','results','artifacts','target','node_modules')) or any(x.endswith('-results') for x in parts) or (any(x.startswith(('ci-million-','run-')) for x in parts) and ('benchmarks' in parts or 'benches' in parts)):return 'generated historical raw evidence: retain through exact immutable run/receipt references, not fixture copies'
    return 'candidate'

def get(path):return json.loads(subprocess.check_output(['gh','api',path],timeout=60))
def inventory(repo,revision):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repo) or not re.fullmatch('[0-9a-f]{40}',revision):raise ValueError('Exact public repository and immutable 40-hex commit required')
    r=get(f'repos/{repo}');
    if r['private'] or r.get('visibility','public')!='public':raise ValueError('Private inventory is forbidden')
    c=get(f'repos/{repo}/commits/{revision}')
    if c['sha']!=revision:raise ValueError('Reference identity differs')
    tree=get(f'repos/{repo}/git/trees/{revision}?recursive=1')
    if tree['truncated']:raise ValueError('Incomplete tree inventory; explicit subtree scope required')
    rows=[];excluded=collections.Counter()
    for x in tree['tree']:
        if x['type']!='blob':continue
        reason=classify(x['path'])
        if reason=='candidate':rows.append({'path':x['path'],'git_blob_sha1':x['sha'],'bytes':x.get('size'),'status':'candidate_requires_file_license_and_semantic_review'})
        elif reason:excluded[reason]+=1
    return {'schema_version':1,'repository':repo,'source_revision':revision,'repository_license_metadata':(r.get('license') or {}).get('spdx_id'),'visibility':'public','status':'candidate_inventory_not_admitted','method':'Public Git tree path metadata only; excluded restricted/private/proprietary research paths. File-level license and semantic scope must be reviewed before admission.','entries':rows,'excluded_summary':dict(excluded)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('refs',type=pathlib.Path,help='JSON list of repository/source_revision objects');p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();out=a.output.resolve()
    if out==ROOT or ROOT in out.parents:raise ValueError('Proposed inventory output must be outside repo for review')
    out.mkdir(parents=True,exist_ok=True)
    for x in json.loads(a.refs.read_text()):
        d=inventory(x['repository'],x['source_revision']);p=out/(d['repository'].replace('/','--')+'.json')
        with p.open('x') as f:json.dump(d,f,indent=2);f.write('\n')
        print(d['repository'],d['source_revision'],len(d['entries']))
if __name__=='__main__':main()
