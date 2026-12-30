#!/usr/bin/env python3
"""Independent owned PGN fixture and typed query oracle, no format decoder."""
import argparse
import hashlib
import json
import copy
from pathlib import Path
import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
SHORT = ROOT / "fixtures/cases/query-missing-facts-001.pgn"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def neg(a):
    return None if a is None else not a


def both(a, b):
    return False if a is False or b is False else True if a is True and b is True else None


def either(a, b):
    return True if a is True or b is True else False if a is False and b is False else None


def key(b):
    return " ".join(b.fen(en_passant="legal").split()[:4])


def packed(m):
    return m.from_square | (m.to_square << 6) | ({chess.KNIGHT: 1, chess.BISHOP: 2, chess.ROOK: 3, chess.QUEEN: 4}.get(m.promotion, 0) << 12)


def generate(receipt):
    raw = SHORT.read_bytes()
    assert digest(raw) == "610a17ca72370709b5579946e67f6b70647b16fba320226d4025617a09d41452"
    rows = [raw.decode().rstrip()]
    # Deliberate synthetic structural long-body cases: legal knight transitions
    # repeated after ordinary tournament draw thresholds, not realistic games.
    for plies, rating, event in ((0, None, "Empty"), (1023, 2100, "Alpha"),
                                 (1024, None, "Beta"), (1025, 2600, "Alpha")):
        b = chess.Board()
        moves = []
        cycle = ["Nf3", "Nf6", "Ng1", "Ng8"]
        for ply in range(plies):
            if ply % 2 == 0:
                moves.append(f"{ply//2+1}.")
            m = b.parse_san(cycle[ply % 4])
            assert b.san(m) == cycle[ply % 4]
            moves.append(b.san(m)); b.push(m)
        tags = [("Event", event), ("Site", "PlyLab"), ("Date", "????.??.??"),
                ("Round", "1"), ("White", "Synthetic A"), ("Black", "Synthetic B"),
                ("Result", "1/2-1/2")]
        if rating is not None:
            tags += [("WhiteElo", str(rating))]
        rows.append("\n".join(f'[{k} "{v}"]' for k, v in tags) + "\n\n" + " ".join(moves + ["1/2-1/2"]))
    out = receipt / "source.pgn"
    out.write_text("\n\n".join(rows) + "\n", encoding="utf-8")
    print(json.dumps({"source_sha256": digest(out.read_bytes()), "authored_short_sha256": digest(raw), "records": 12, "long_body_plies": [0,1023,1024,1025], "scope": "legal transitions repeated deliberately beyond real-game draw thresholds for structural count alias regression"}))


def records(path):
    result = []
    with path.open(encoding="utf-8") as stream:
        while (g := chess.pgn.read_game(stream)) is not None:
            assert not g.errors, (path, g.errors, g.headers)
            rating = g.headers.get("WhiteElo")
            rating = int(rating) if rating and rating.isdecimal() and int(rating)>0 else None
            b = g.board(); words = []; positions = [key(b)]
            for mv in g.mainline_moves():
                words.append(packed(mv)); b.push(mv);positions.append(key(b))
            result.append({"event":g.headers["Event"],"rating":rating,"words":words,"positions":positions,"result":g.headers["Result"]})
    return result


def truth(rows):
    e4=chess.Board();e4.push_san("e4");nf3=chess.Board();nf3.push_san("Nf3")
    target=key(e4);ntarget=key(nf3)
    facts=[]; opening={}
    for n,r in enumerate(rows,1):
        high=None if r["rating"] is None else r["rating"]>=2400
        alpha=r["event"]=="Alpha"; hit=target in r["positions"][1:21]; length=len(r["words"])
        facts.append({"all":True,"rating_high":high,"rating_not_high":neg(high),"missing_rating":high is None,
                      "present_rating":high is not None,"rating_or_alpha":either(high,alpha),
                      "rating_and_e4":both(high,hit),"not_rating_and_e4":both(neg(high),hit),
                      "missing_or_high":either(high is None,high),"nonempty":length>0,
                      "length0":length==0,"length1023":length==1023,"length1024":length==1024,
                      "length1025":length==1025,"long":length>=1024,
                      "long_and_missing":length>=1024 and high is None,
                      "not_long":length<1024,"position_e4":hit})
    filt={k:[i for i,r in enumerate(facts,1) if r[k] is True] for k in facts[0]}
    # Opening statistics are the first matching position's next move, once per game.
    for name, target, pred in (("e4_all",target,lambda r:True),("nf3_all",ntarget,lambda r:True),
                               ("nf3_long",ntarget,lambda r:len(r["words"])>=1024)):
        count=0;cont={}
        for r in rows:
            if not pred(r) or target not in r["positions"]: continue
            idx=r["positions"].index(target)
            if idx>=len(r["words"]):continue
            count+=1;w=str(r["words"][idx]);cont[w]=cont.get(w,0)+1
        opening[name]={"count":count,"continuations":cont}
    return filt,opening


def verify(receipt):
    source=records(receipt/"source.pgn")
    assert len(source)==12 and [len(x["words"]) for x in source[-4:]]==[0,1023,1024,1025]
    # Both independent official format imports/exports must preserve the tested
    # semantic projection, with only missing rating spellings normalized.
    for format in ("si4","si5"):
        official=records(receipt/f"official-{format}.pgn")
        assert official==source,(format, len(official),[len(x["words"]) for x in official], [x["rating"] for x in official])
    filt,opening=truth(source)
    native=json.loads((receipt/"native.json").read_text())
    assert native["si4"]==native["si5"]
    def check(n):
        assert n["facts"]==filt,(n["facts"],filt)
        assert n["openings"]==opening,(n["openings"],opening)
        assert n["words"]==[r["words"] for r in source]
        assert n["errors"]=={"cursor_query_mismatch":True,"pre_cancelled":True,"invalid_hidden_leaf":True}
    check(native["si4"]);check(native["si5"])
    # Plant exactly the 1024→0 count alias and ensure independent gate refuses it.
    bad=copy.deepcopy(native["si5"]);bad["facts"]["length0"].append(11)
    try:check(bad)
    except AssertionError:pass
    else:raise AssertionError("planted modulo count survived")
    print(json.dumps({"games":len(source),"decoded_plies":sum(len(r["words"]) for r in source),
                      "facts":filt,"openings":opening,"official_formats":["si4","si5"],"exact_decoded_words":True,
                      "negative_control":"1024-ply body misclassified as zero rejected","source_sha256":digest((receipt/"source.pgn").read_bytes())}, indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("action",choices=("generate","verify"));p.add_argument("receipt",type=Path);a=p.parse_args()
    (generate if a.action=="generate" else verify)(a.receipt)
