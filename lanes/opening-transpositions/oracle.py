#!/usr/bin/env python3
"""Independent source parsing and score-free position witnesses, using python-chess in its own process."""
from collections import defaultdict, Counter
import csv
import hashlib
import json
from pathlib import Path
import sys
import io
import copy
import chess
import chess.pgn

LANE=Path(__file__).resolve().parent

def key(b):
    return b.epd(en_passant="legal")

def word(b,m):
    # Published Move2 contract; castling is king-to-rook.
    uci=b.uci(m,chess960=True)
    return chess.parse_square(uci[:2]) | chess.parse_square(uci[2:4])<<6 | {"n":1,"b":2,"r":3,"q":4}.get(uci[4:],0)<<12

def generate(target):
    assert chess.__version__=="1.11.2"
    manifest=json.loads((LANE/"manifest.json").read_text())
    assert manifest["license"]=="CC0-1.0"
    for name, entry in manifest["files"].items():
        raw=(LANE/"data"/name).read_bytes()
        assert len(raw)==entry["bytes"] and hashlib.sha256(raw).hexdigest()==entry["sha256"]
    lines=[]; groups=defaultdict(list); terminals=set(); pgn=[]
    for path in sorted((LANE/"data").glob("*.tsv")):
        with path.open(encoding="utf-8") as f:
            for row in csv.DictReader(f,delimiter="\t"):
                g=chess.pgn.read_game(io.StringIO(row["pgn"]+" *"))
                assert g is not None and not g.errors
                b=g.board(); assert b==chess.Board()
                words=[]; sans=[]; positions=[key(b)]
                for m in g.mainline_moves():
                    sans.append(b.san(m));words.append(word(b,m));b.push(m);positions.append(key(b))
                assert len(positions)==len(set(positions)) # first occurrence semantics unambiguous in this source
                index=len(lines)+1
                for i in range(1,len(positions)):
                    groups[positions[i]].append((index,i,tuple(words[:i]),words[i] if i<len(words) else None))
                assert positions[-1] not in terminals
                terminals.add(positions[-1])
                lines.append({"id":index,"words":words,"sans":sans,"epds":positions})
                # Synthetic draw terminal is a representable shared standard-mainline projection, never a real game result.
                pgn.append(f'[Event "Opening path {index:04d}"]\n[Site "?"]\n[Date "????.??.??"]\n[Round "?"]\n[White "?"]\n[Black "?"]\n[Result "1/2-1/2"]\n[ECO "{row["eco"]}"]\n\n{row["pgn"]} 1/2-1/2\n\n')
    assert len(lines)==manifest["source_rows"] and sum(len(x["words"]) for x in lines)==manifest["total_plies"]
    # One deterministic witness per depth band, selecting high distinct paths & occurrence count; include terminal and legal-EP probes.
    transpositions={epd:occ for epd,occ in groups.items() if len({x[2] for x in occ})>1}
    chosen=[]
    def add(pool):
        if not pool:return
        epd=min(pool,key=lambda k:(-len({x[2] for x in groups[k]}),-len(groups[k]),k))
        if epd not in chosen:chosen.append(epd)
    for lower,upper in [(4,5),(6,7),(8,9),(10,11),(12,15),(16,36)]:
        pool=[k for k,v in transpositions.items() if lower<=min(x[1] for x in v)<=upper]
        add(pool)
        add([k for k in pool if k not in chosen and any(x[3] is None for x in groups[k])])
    add([k for k in groups if k.split()[-1]!="-" and k not in chosen])
    add([k for k in groups if k in terminals and len(groups[k])==1 and k not in chosen])
    assert len(chosen)>=8
    witnesses=[]
    for epd in chosen:
        occ=groups[epd]; counts=Counter("terminal" if x[3] is None else str(x[3]) for x in occ)
        witnesses.append({"epd":epd,"paths":len({x[2] for x in occ}),"ids":[x[0] for x in occ],"continuations":dict(counts),"count":len(occ)})
        assert len({x[0] for x in occ})==len(occ)
    target.mkdir(exist_ok=False)
    (target/"opening-paths.pgn").write_text("".join(pgn),encoding="utf-8")
    (target/"expected.json").write_text(json.dumps({"rows":lines,"witnesses":witnesses,"transposition_groups":len(transpositions),"source_terminal_keys":len(terminals)},sort_keys=True,separators=(",",":"))+"\n",encoding="utf-8")
    print(json.dumps({"rows":len(lines),"plies":sum(len(x["words"]) for x in lines),"transposition_groups":len(transpositions),"witnesses":len(witnesses),"terminal_keys":len(terminals)}))
def verify(expected,native):
    assert native["rows"]==expected["rows"]
    actual=native["drivers"]
    want=[{k:w[k] for k in ["epd","ids","count","continuations"]} for w in expected["witnesses"]]
    assert set(actual)=={"pgnvault","plybyte-compact","plybyte-balanced","plybyte-extended","scidvault"}
    for key,value in actual.items():
        assert value==want,key
    assert native["board96_roundtrips"]==sum(len(r["epds"]) for r in expected["rows"])
def check(expected,actual):
    verify(expected,actual)
    planted=0
    for kind in ("move2","identity","membership","count","continuation"):
        x=copy.deepcopy(actual)
        if kind=="move2":x["rows"][0]["words"][0]^=1
        elif kind=="identity":x["rows"][0]["epds"][-1]="bad"
        elif kind=="membership":x["drivers"]["plybyte-balanced"][0]["ids"].pop()
        elif kind=="count":x["drivers"]["scidvault"][0]["count"]+=1
        else:x["drivers"]["pgnvault"][0]["continuations"]["bogus"]=1
        try:verify(expected,x)
        except AssertionError:planted+=1
    assert planted==5
    print(json.dumps({"rows":len(expected["rows"]),"plies":sum(len(x["words"]) for x in expected["rows"]),"witnesses":len(expected["witnesses"]),"transposition_groups":expected["transposition_groups"],"drivers":len(actual["drivers"]),"board96_roundtrips":actual["board96_roundtrips"],"negative_controls_rejected":planted,"scope":"synthetic standard mainline draw projection of CC0 opening definitions, not games or timings"}))
if __name__=="__main__":
    if sys.argv[1]=="generate":generate(Path(sys.argv[2]))
    else:check(*[json.loads(Path(p).read_text()) for p in sys.argv[2:]])
