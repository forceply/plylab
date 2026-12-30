#!/usr/bin/env python3
"""Separate python-chess public API process: full common semantic tree plus text attachment projection."""
import argparse,hashlib,json,pathlib
import chess.pgn
from adversarial_oracle import fen,word
def parse(path):
    rows=[]
    def children(n):
        b=n.board()
        return [{"word":word(b,c.move),"before":c.starting_comment,"after":c.comment,
                 "nags":sorted(c.nags),"children":children(c)} for c in n.variations]
    with path.open(encoding="utf-8") as f:
        while (g:=chess.pgn.read_game(f)) is not None:
            assert not g.errors,(path,g.errors)
            rows.append({"event":g.headers["Event"],"result":g.headers["Result"],
                         "start":fen(g.board()),"root":g.comment,"tree":children(g)})
    return rows
def main():
    assert __debug__
    p=argparse.ArgumentParser();p.add_argument("fixtures",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    cases=[]
    for name in ("native-parity","checked-export-rich"):
        source=a.fixtures/(name+".pgn");want=parse(source)
        if name=="native-parity":
            # python-chess's ordinary parser drops the source semicolon
            # comment. Independently authored fixture text explicitly places
            # it after e5; require the emitted brace representation there.
            assert "e5 ;line comment" in source.read_text()
            e5=want[0]["tree"][0]["children"][0]
            assert e5["word"]==2356 and e5["after"]==""
            e5["after"]="line comment"
        for mode in ("driver","compact","balanced","extended"):
            target=a.out/(name+"-"+mode+".pgn")
            assert parse(target)==want,(name,mode,parse(target),want)
            cases.append({"fixture":name,"mode":mode,"games":len(want),"sha256":hashlib.sha256(target.read_bytes()).hexdigest()})
    print(json.dumps({"status":"PASS","comparison":"independent semantic tree, comments, NAGs, result and start","cases":cases},indent=2))
if __name__=="__main__":main()
