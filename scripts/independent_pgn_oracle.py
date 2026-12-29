#!/usr/bin/env python3
"""Independent black-box public python-chess oracle for the small authored PGN fixture.

This separate test process is not a ForcePly production dependency. No restricted
implementation source inspected. Install exact `chess==1.11.2` in isolated venv.
"""
import argparse,hashlib,json,pathlib
import chess.pgn
if not __debug__:raise RuntimeError("Independent oracle cannot run with disabled assertions")

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def child(n):
    return {'uci':n.move.uci(),'comment':n.comment,'starting_comment':n.starting_comment,'nags':sorted(n.nags),'children':[child(c) for c in n.variations]}
def parse(path):
    games=[]
    with path.open(encoding='utf-8') as f:
        while (g:=chess.pgn.read_game(f)) is not None:
            if g.errors:raise ValueError(f'Independent parser errors: {g.errors}')
            games.append({'headers':dict(g.headers),'comment':g.comment,'children':[child(c) for c in g.variations]})
    return games

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=pathlib.Path);p.add_argument('expected',type=pathlib.Path);p.add_argument('export',type=pathlib.Path);p.add_argument('native_receipt',type=pathlib.Path);a=p.parse_args();e=json.loads(a.expected.read_text());r=json.loads(a.native_receipt.read_text());assert sha(a.input)==e['source_sha256']==r['input_sha256'];assert sha(a.export)==r['export_sha256'];assert r['query']==e['expected_query'];assert r['mainline_plies']==e['expected_mainline_plies'];assert r['games']==len(e['expected_games'])
    for label,pgn in [('input',a.input),('canonical-export',a.export)]:
        got=parse(pgn)
        assert got==e['expected_games'],(label,json.dumps(got,ensure_ascii=False),json.dumps(e['expected_games'],ensure_ascii=False))
    print(json.dumps({'schema_version':1,'case_id':e['case_id'],'cohort':r['cohort'],'status':'PASS','native':r,'oracle':{'package':'chess','version':chess.__version__,'expected_sha256':sha(a.expected),'independent_input_and_export_exact_tree':True},'scope':'small authored previous published coherent native subset only; no performance or current full ecosystem claim'},indent=2))
if __name__=='__main__':main()
