#!/usr/bin/env python3
"""Independent PGN semantic projection of generated CBH/2CBH; competitor output is evidence, not oracle truth."""
import argparse,json,pathlib
import chess,chess.pgn
EXPECTED=["e2e4 e7e5 g1f3 b8c6","d2d4 d7d5 c2c4 e7e6","c2c4 e7e5 b1c3 g8f6","g1f3 d7d5 d2d4 g8f6"]
def parse(p):
    rows=[]
    with p.open(encoding="utf-8-sig") as f:
        while (g:=chess.pgn.read_game(f)) is not None:
            if g.errors:raise ValueError(str(g.errors))
            nodes=list(g.mainline())
            rows.append({"moves":" ".join(m.uci() for m in g.mainline_moves()),
                         "white":g.headers["White"],"black":g.headers["Black"],"event":g.headers["Event"],
                         "result":g.headers["Result"],"comment":nodes[0].comment if nodes else "",
                         "nags":sorted(nodes[0].nags) if nodes else [],
                         "mainline_only":all(len(n.variations)<=1 for n in [g,*nodes])})
    return rows
def expected():
    return [{"moves":s,"white":"Morphy","black":"Anderssen","event":"Paris","result":"1-0",
             "comment":f"Authored comment {i+1}","nags":[1],"mainline_only":True} for i,s in enumerate(EXPECTED)]
def native(out):
    rows=expected()
    for group in ("common","edge"):
        for family in ("classic","modern"):
            p=out/f"{group}-{family}.pgn"
            assert parse(p)==rows,(p,parse(p),rows)
    return {"status":"PASS","expected":rows,"independent_active_projection":True}
def competitor(out):
    want=expected(); results=[]
    for family in ("classic","modern"):
        p=out/f"oschess-{family}.pgn"; status=out/f"oschess-{family}.status"
        code=int(status.read_text())
        if code!=0 or not p.exists():
            results.append({"family":family,"status":"unqualified-executable-rejection","exit":code})
            continue
        try: got=parse(p)
        except Exception as e:
            results.append({"family":family,"status":"unqualified-invalid-pgn","error":str(e)})
            continue
        # Do not designate either implementation as ground truth; compare
        # actual outputs against independently authored input expectations.
        differences=[]
        if len(got)!=len(want):differences.append({"record_count":[len(want),len(got)]})
        for index,(a,b) in enumerate(zip(want,got),1):
            for k,v in a.items():
                if b[k]!=v:differences.append({"record": index,"field":k,"expected":v,"actual":b[k]})
        results.append({"family":family,"status":"exact-common-projection" if not differences else "observed-discrepancy","differences":differences,"actual":got})
    return {"scope":"four active authored ordinary games; no timing or malformed/deleted/non-game equivalence inferred","results":results}
if __name__=="__main__":
    assert __debug__
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["native","competitor"]);p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    print(json.dumps((native if a.mode=="native" else competitor)(a.out),indent=2))
