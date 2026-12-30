#!/usr/bin/env python3
"""Independent authored source facts, Strong Kleene predicates and ordered witnesses."""
import argparse, hashlib, json, pathlib, copy
import chess, chess.pgn
# Independent three-valued logical truth: None is unknown, not false.
def neg(a):return None if a is None else not a
def both(a,b):return False if a is False or b is False else True if a is True and b is True else None
def either(a,b):return True if a is True or b is True else False if a is False and b is False else None
def expected(path):
    rows=[]
    with path.open(encoding="utf-8") as f:
        while (g:=chess.pgn.read_game(f)) is not None:
            assert not g.errors
            rating=g.headers.get("WhiteElo")
            high=int(rating)>=2400 if rating is not None and rating.isdecimal() else None
            alpha=g.headers["Event"]=="Alpha"
            target=chess.Board();target.push_san("e4")
            b=g.board();hit=False
            def key(b):return " ".join(b.fen(en_passant="legal").split()[:4])
            for mv in g.mainline_moves():
                b.push(mv)
                hit |= key(b)==key(target)
            rows.append({"rating_high":high,"rating_not_high":neg(high),"missing_rating":high is None,"present_rating":high is not None,
                         "rating_or_alpha":either(high,alpha),"rating_and_e4":both(high,hit),"not_rating_and_e4":both(neg(high),hit),"missing_or_high":either(high is None,high)})
    assert len(rows)==8
    return {k:[i for i,r in enumerate(rows,1) if r[k] is True] for k in rows[0]}
def verify(want,got):
    for driver in ("pgnvault","plybyte","scidvault"):
        assert got[driver]["facts"]==want,(driver,got[driver]["facts"],want)
        assert got[driver]["errors"]=={"cursor_query_mismatch":True,"invalid_hidden_leaf":True,"pre_cancelled":True}
def main():
    assert __debug__
    p=argparse.ArgumentParser();p.add_argument("source",type=pathlib.Path);p.add_argument("native",type=pathlib.Path);a=p.parse_args()
    want=expected(a.source);got=json.loads(a.native.read_text());verify(want,got)
    assert want["missing_rating"]==[4,6] and want["rating_not_high"]==[3] and want["not_rating_and_e4"]==[]
    bad=copy.deepcopy(got);bad["pgnvault"]["facts"]["rating_not_high"]=[3,4,6]
    try:verify(want,bad)
    except AssertionError:pass
    else:raise AssertionError("planted unknown-as-false negation survived")
    print(json.dumps({"status":"PASS","source_sha256":hashlib.sha256(a.source.read_bytes()).hexdigest(),"expected":want,"negative_control":"unknown-as-false negation rejected"},indent=2))
if __name__=="__main__":main()
