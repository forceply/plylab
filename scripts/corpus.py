#!/usr/bin/env python3
"""Bounded, checksum-addressed Lichess standard-rated corpus acquisition.

Plans do not download. Only whole-source SHA verification admits derived prefixes.
No giant files in Git; write exclusively to an explicitly chosen external scratch directory.
"""
import argparse, hashlib, json, pathlib, shutil, subprocess, tempfile, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
CATALOG=ROOT/'fixtures/corpus-sources.json'
BUFFER=1024*1024

def select(catalog,tier):
    candidates=[(s,t) for s in catalog['sources'] for t in s['tiers'] if t['id']==tier]
    if len(candidates)!=1:raise ValueError('Unknown or duplicate tier')
    s,t=candidates[0]
    if not 0<t['games']<=s['source_games'] or not s['url'].startswith('https://database.lichess.org/standard/') or not s['url'].endswith('.pgn.zst'):raise ValueError('Invalid source plan')
    return s,t

def download(source,dst):
    h=hashlib.sha256();n=0;req=urllib.request.Request(source['url'],headers={'User-Agent':'PlyLab public CC0 corpus acquisition (https://github.com/forceply/plylab)'})
    with urllib.request.urlopen(req,timeout=60) as response,dst.open('xb') as f:
        declared=response.headers.get('Content-Length')
        if declared and int(declared)>source['archive_max_bytes']:raise ValueError('Source archive exceeds byte cap')
        while block:=response.read(BUFFER):
            n+=len(block)
            if n>source['archive_max_bytes']:raise ValueError('Source archive exceeds byte cap')
            h.update(block);f.write(block)
    if h.hexdigest()!=source['archive_sha256']:raise ValueError('Source archive SHA-256 mismatch')
    return n

def derive(source,tier,archive,dst):
    h=hashlib.sha256();n=0;count=0;buf=[];record_bytes=0
    p=subprocess.Popen(['zstd','-dc',str(archive)],stdout=subprocess.PIPE)
    try:
        with dst.open('xb') as f:
            def emit():
                nonlocal n,count,record_bytes
                if not buf[0].startswith(b'[Event '):raise ValueError('Source record without Event start')
                count+=1
                if count<=tier['games']:
                    raw=b''.join(buf);n+=len(raw)
                    if n>tier['max_output_bytes']:raise ValueError('Derived output exceeds byte cap')
                    f.write(raw);h.update(raw)
                record_bytes=0
            for line in p.stdout:
                if line.startswith(b'[Event ') and buf:emit();buf=[]
                if not buf and not line.strip():continue
                record_bytes+=len(line)
                if record_bytes>8*1024*1024:raise ValueError('Unexpectedly oversized source record')
                buf.append(line)
            if buf:emit()
        if p.wait()!=0:raise ValueError('Archive decompression failed')
    finally:
        if p.poll() is None:p.kill();p.wait()
    if count!=source['source_games'] or count<tier['games']:raise ValueError(f'Unexpected complete source game count: {count}')
    digest=h.hexdigest()
    if tier['expected_sha256'] and digest!=tier['expected_sha256']:raise ValueError('Derived prefix SHA-256 mismatch')
    return {'schema_version':1,'source_id':source['id'],'tier':tier['id'],'source_archive_sha256':source['archive_sha256'],'full_source_games':count,'derived_games':tier['games'],'derived_bytes':n,'derived_sha256':digest,'status':'observed_derived_bytes_not_semantic_qualification','selection':'lichess-standard-event-prefix-v1','license':'CC0-1.0'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('tier');p.add_argument('--acquire',action='store_true');p.add_argument('--scratch',type=pathlib.Path);p.add_argument('--allow-large',action='store_true');a=p.parse_args();d=json.loads(CATALOG.read_text());s,t=select(d,a.tier);need=s['archive_max_bytes']+t['max_output_bytes']+128*1024*1024
    print(json.dumps({'source':s['id'],'tier':t,'source_archive_sha256':s['archive_sha256'],'required_free_bytes':need,'license':d['license'],'mode':'acquire' if a.acquire else 'plan'},indent=2),flush=True)
    if not a.acquire:return
    if t['games']>=10_000_000 and not a.allow_large:raise ValueError('Explicit --allow-large required after runner capacity review')
    if a.scratch is None:raise ValueError('--scratch outside repository required')
    scratch=a.scratch.resolve()
    if scratch==ROOT or ROOT in scratch.parents:raise ValueError('Corpus output must remain outside tracked repository')
    scratch.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(scratch).free<need:raise ValueError('Insufficient free disk under explicit budget')
    out=scratch/f'{t["id"]}.pgn';receipt=scratch/f'{t["id"]}.json'
    if out.exists() or receipt.exists():raise ValueError('Refusing to overwrite existing corpus or receipt')
    with tempfile.TemporaryDirectory(prefix='plylab-acquire-',dir=scratch) as name:
        temp=pathlib.Path(name);archive=temp/'source.pgn.zst';dest=temp/'derived.pgn';n=download(s,archive);r=derive(s,t,archive,dest);r['source_archive_bytes']=n
        # Commit only after checksum, complete count and derived identity checks. Hard-link no-clobber.
        import os
        staged=temp/'receipt.json';staged.write_text(json.dumps(r,indent=2)+'\n')
        os.link(dest,out)
        try:os.link(staged,receipt)
        except BaseException:out.unlink();raise
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
