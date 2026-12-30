#!/usr/bin/env python3
"""Independent source-grounded rich reader checks; no competitor implementation inspection."""
import argparse,json,pathlib
import chess,chess.pgn
def read(p):
    rows=[]
    with p.open(encoding="utf-8-sig") as f:
        while (g:=chess.pgn.read_game(f)) is not None:
            assert not g.errors,g.errors
            rows.append(g)
    return rows
def check(name,games):
    if name in ("classic","modern"):
        assert len(games)==(1 if name=="classic" else 2)
        g=games[0]
        assert g.comment=="Root note"
        assert len(g.variations)==1
        e4=g.variations[0];assert e4.move.uci()=="e2e4"
        assert len(e4.variations)==2
        e5,c5=e4.variations
        assert e5.move.uci()=="e7e5" and e5.comment=="Main reply"
        assert len(e5.variations)==1 and e5.variation(0).move.uci()=="g1f3"
        assert c5.move.uci()=="c7c5" and c5.starting_comment=="Alternative before"
        assert c5.comment=="Alternative after" and c5.nags=={1}
        assert not c5.variations and not e5.variation(0).variations
        if name=="modern":
            x=games[1];b=x.board()
            assert b.chess960 and b.chess960_pos()==0
            assert [m.uci() for m in x.mainline_moves()]==["d2d4"]
    else:
        assert len(games)==8
        lines=["a2a3","b2b3","c2c3","e2e4 c7c5 c2c3","d2d4","f2f3","g2g3","h2h3"]
        assert [" ".join(m.uci() for m in g.mainline_moves()) for g in games]==lines
        for i,g in enumerate(games):
            assert g.headers["Event"]=="Practice match"
            if i==3:
                comment=g.variation(0).comment
                for text in ("QuotedWhite","QuotedBlack","Practice match","Example source","Example annotator","The quoted line was a useful comparison."):
                    assert text in comment,text
            else:assert "The quoted line was a useful comparison." not in g.variation(0).comment
    return {"games":len(games),"status":"exact-authored-facts"}
def main():
    assert __debug__
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);p.add_argument("--competitor",action="store_true");a=p.parse_args()
    modes=("classic","modern","revision5","revision6")
    result={}
    for name in modes:
        f=a.out/(("oschess-" if a.competitor else "")+name+".pgn")
        if a.competitor:
            status=int((a.out/("oschess-"+name+".status")).read_text())
            if status!=0 or not f.exists():result[name]={"status":"unqualified-executable-rejection","exit":status};continue
            try: result[name]=check(name,read(f))
            except Exception as e:result[name]={"status":"observed-discrepancy","error":str(e)}
        else:result[name]=check(name,read(f))
    if not a.competitor:
        assert (a.out/"revision5.pgn").read_bytes()==(a.out/"revision6.pgn").read_bytes()
        result["revision5_6_exact_bytes"]=True
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
