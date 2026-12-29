#!/usr/bin/env python3
"""Separate public python-chess black-box process; no implementation source reuse."""
import argparse
import hashlib
import json
import pathlib
import random
import time
import tempfile
import copy

import chess
import chess.pgn

SEED = 0x504C594C4142
CASES = [
    ("initial", chess.STARTING_FEN, False),
    ("kiwipete", "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1", False),
    ("standard-castles", "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1", False),
    ("960-castles", "r1k4r/8/8/8/8/8/8/R1K4R w AHah - 0 1", True),
    ("960-king-on-g", "r5kr/8/8/8/8/8/8/R5KR w AHah - 0 1", True),
    ("960-king-on-c", "r1k4r/8/8/8/8/8/8/R1K4R b AHah - 0 1", True),
    ("ep-legal", "4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 15", False),
    ("ep-pinned", "k3r3/8/8/3pP3/8/8/8/4K3 w - d6 0 1", False),
    ("promotion", "4k3/P7/8/8/8/8/7p/4K3 w - - 0 1", False),
    ("promotion-capture", "1r2k3/P7/8/8/8/8/7p/4K3 w - - 0 1", False),
    ("disambiguation", "4k3/8/8/8/8/2N1N3/8/4K3 w - - 0 1", False),
    ("in-check", "4k3/8/8/8/8/8/4r3/4K3 w - - 0 1", False),
    ("mate", "7k/6Q1/6K1/8/8/8/8/8 b - - 0 1", False),
    ("stalemate", "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1", False),
]

def fen(board):
    # X-FEN / Shredder-FEN spellings are semantically equivalent: preserve
    # exact rook-square castling rights, side, clocks and EP square via normalization.
    return board.fen(shredder=True, en_passant="fen")

def input_fen(board):
    return board.fen(shredder=board.chess960, en_passant="fen")

def word(board, move):
    # Published ForcePly moves2 contract: king-to-rook castling, low six
    # origin bits, destination shifted six, N/B/R/Q promotion mapped 1..4.
    if not move:
        return 65535
    uci = board.uci(move, chess960=True)
    src, dst = chess.parse_square(uci[:2]), chess.parse_square(uci[2:4])
    promote = {"n": 1, "b": 2, "r": 3, "q": 4}.get(uci[4:], 0)
    return src | dst << 6 | promote << 12

def generate(path, extended):
    rng = random.Random(SEED)
    rows = []
    for ident, f, c960 in CASES:
        b = chess.Board(f, chess960=c960)
        assert b.is_valid(), ident
        rows.append({"id": ident, "fen": f, "chess960": c960})
    for game in range(24 if extended else 4):
        b = chess.Board() if game % 2 == 0 else chess.Board.from_chess960_pos(rng.randrange(960))
        for ply in range(100 if extended else 40):
            if ply % 4 == 0:
                rows.append({"id": f"seed-{game}-{ply}", "fen": input_fen(b), "chess960": b.chess960})
            moves = sorted(b.legal_moves, key=lambda m: b.uci(m, chess960=True))
            if not moves:
                break
            b.push(rng.choice(moves))
    path.write_text(json.dumps(rows, indent=2) + "\n")

def expected(board):
    out = []
    for mv in board.legal_moves:
        san = board.san(mv)
        uci = board.uci(mv, chess960=True)
        packed = word(board, mv)
        nxt = board.copy(stack=False)
        nxt.push(mv)
        out.append({"uci": uci, "word": packed, "san": san, "fen": fen(nxt), "check": nxt.is_check()})
    return sorted(out, key=lambda item: item["uci"])

def verify_rules(inputs, output):
    cases = json.loads(inputs.read_text())
    native = json.loads(output.read_text())
    assert [c["id"] for c in cases] == [n["id"] for n in native]
    total = 0
    for c, n in zip(cases, native):
        b = chess.Board(c["fen"], chess960=c["chess960"])
        assert fen(chess.Board(n["source"]["fen"], chess960=b.chess960)) == fen(b), c["id"]
        assert n["source"]["check"] == b.is_check(), c["id"]
        actual = []
        for m in n["moves"]:
            actual.append({"uci": m["uci"], "word": m["word"], "san": m["san"],
                           "fen": fen(chess.Board(m["next"]["fen"], chess960=b.chess960)), "check":m["next"]["check"]})
        assert actual == expected(b), (c["id"], c["fen"], actual, expected(b))
        total += len(actual)
    return {"positions": len(cases), "legal_transitions": total, "seed": SEED, "input_sha256": hashlib.sha256(inputs.read_bytes()).hexdigest()}

def tree(game):
    # Common semantic intersection: python-chess merges some comment
    # attachment forms; native/WASM explicit attachment tests are separate.
    def walk(node):
        board = node.board()
        return [{"word": word(board, child.move), "nags": sorted(child.nags), "children": walk(child)} for child in node.variations]
    return {"event": game.headers.get("Event"), "result": game.headers.get("Result"),
            "initial_fen": fen(game.board()), "tree": walk(game)}

def parse_pgn(path):
    games = []
    with path.open(encoding="utf-8") as f:
        while (g := chess.pgn.read_game(f)) is not None:
            assert not g.errors, (str(path), g.errors)
            games.append(tree(g))
    assert games, path
    return games

def verify_pgn(source, native, wasm):
    expect = parse_pgn(source)
    assert parse_pgn(native) == expect, source
    assert parse_pgn(wasm) == expect, source
    return {"games": len(expect), "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "oracle_projection": expect}

def verify_attachments(name, native, wasm):
    a, b = map(lambda p: json.loads(p.read_text()), (native, wasm))
    assert a == b, name
    # Independently read the two source fixture strings: initial comment before
    # the first move indicator; before/after tagged alternatives and semicolon.
    if name == "native-parity.pgn":
        assert len(a) == 2
        first=a[0]; main=first["moves"]; alt=main[0]["alternatives"][0]["moves"]
        assert first["initial"]==["initial"] and main[0]["after"]==["after"]
        assert alt[0]["before"]==["before"] and alt[0]["nags"]==[65535]
        assert main[1]["after"]==["line comment"]
        assert len(alt[1]["alternatives"])==1
    elif name == "checked-export-rich.pgn":
        assert len(a)==6
        main=a[0]["moves"]
        assert main[0]["before"]==["before"] and main[0]["nags"]==[255]
        assert main[2]["after"]==["after"]
        assert len(main[0]["alternatives"][0]["moves"][1]["alternatives"])==1
        assert a[1]["moves"][1]["word"]==65535
        assert a[1]["moves"][1]["alternatives"][0]["moves"][1]["word"]==65535
    else: raise AssertionError(name)
    return {"games":len(a),"independent_attachment_checks":True}

def timing(inputs):
    cases=json.loads(inputs.read_text())
    boards=[chess.Board(c["fen"],chess960=c["chess960"]) for c in cases]
    def produce():
        return [sorted(b.uci(m,chess960=True) for m in b.legal_moves) for b in boards]
    want=produce()
    samples=[]
    for _ in range(7):
        t=time.perf_counter_ns()
        got=produce()
        samples.append(time.perf_counter_ns()-t)
        assert got==want
    return {"workload":"warm-legal-uci-set","samples_ns":samples,"moves":want}

def verify_queries(source, native, official=None):
    games=[]
    with source.open(encoding="utf-8") as f:
        while (g:=chess.pgn.read_game(f)) is not None:
            assert not g.errors
            games.append(g)
    assert len(games)==8
    def key(b):return " ".join(b.fen(shredder=True,en_passant="legal").split(" ")[:4])
    e4=chess.Board(); e4.push_san("e4")
    trans=chess.Board()
    for san in ("d4","Nf6","Nf3","d5"):trans.push_san(san)
    def position(target):
        ids=[]; counts={}
        for i,g in enumerate(games,1):
            b=g.board(); matched=False
            for move in g.mainline_moves():
                if key(b)==key(target):
                    matched=True
                    w=str(word(b,move));counts[w]=counts.get(w,0)+1
                b.push(move)
            if key(b)==key(target): matched=True
            if matched:ids.append(i)
        return ids,{"count":len(ids),"continuations":counts}
    e4ids,e4stat=position(e4);tids,tstat=position(trans)
    expected={"all":list(range(1,len(games)+1)),"event_alpha":[i for i,g in enumerate(games,1) if g.headers["Event"]=="Alpha"],"position_e4":e4ids,"position_transposition":tids,"opening_e4":e4stat,"opening_transposition":tstat}
    got=json.loads(native.read_text())
    for k in ("pgnvault","plybyte","scidvault"):assert got[k]==expected,(k,got[k],expected)
    if official:
        assert parse_pgn(official)==parse_pgn(source)
        assert got["official_scid"]==expected
    else:assert got["official_scid"] is None
    return {"expected":expected,"official_export":bool(official)}

def verify_negatives(inputs, native, attachments_native, attachments_wasm):
    # Prove comparator is a gate, not merely a success reporter.
    with tempfile.TemporaryDirectory() as tmp:
        p=pathlib.Path(tmp)/"mutant.json"
        rows=json.loads(native.read_text())
        mutated=copy.deepcopy(rows);mutated[0]["moves"][0]["word"]^=1
        p.write_text(json.dumps(mutated))
        try:verify_rules(inputs,p)
        except AssertionError:pass
        else:raise AssertionError("planted move-word defect survived")
        mutated=copy.deepcopy(rows);mutated[0]["moves"].pop()
        p.write_text(json.dumps(mutated))
        try:verify_rules(inputs,p)
        except AssertionError:pass
        else:raise AssertionError("planted missing legal move survived")
        a=json.loads(attachments_native.read_text())
        a[0]["moves"][0]["alternatives"][0]["moves"][0]["before"]=[]
        p.write_text(json.dumps(a))
        try:verify_attachments("native-parity.pgn",p,attachments_wasm)
        except AssertionError:pass
        else:raise AssertionError("planted attachment defect survived")
    return {"rejected":["wrong-move-word","missing-legal-move","lost-before-comment"]}

def verify_timing(paths):
    import statistics
    modes=[json.loads(p.read_text()) for p in paths]
    assert all(x["workload"]=="warm-legal-uci-set" and x["moves"]==modes[0]["moves"] and len(x["samples_ns"])==7 and min(x["samples_ns"])>0 for x in modes)
    return {"scope":"warm full legal UCI sets only; board setup, startup, SAN, Board96 and serialization excluded", "positions":len(modes[0]["moves"]), "digest":hashlib.sha256(json.dumps(modes[0]["moves"],separators=(",",":")).encode()).hexdigest(),"samples":{k:{"raw_ns":v["samples_ns"],"median_ns":statistics.median(v["samples_ns"])} for k,v in zip(("rust","js","python-chess"),modes)}}

def main():
    assert __debug__, "assertions must remain enabled"
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="mode", required=True)
    g=sub.add_parser("generate");g.add_argument("path",type=pathlib.Path);g.add_argument("--extended",action="store_true")
    vr=sub.add_parser("rules");vr.add_argument("input",type=pathlib.Path);vr.add_argument("native",type=pathlib.Path)
    vp=sub.add_parser("pgn");[vp.add_argument(n,type=pathlib.Path) for n in ("source","native","wasm")]
    at=sub.add_parser("attachments");at.add_argument("name");at.add_argument("native",type=pathlib.Path);at.add_argument("wasm",type=pathlib.Path)
    t=sub.add_parser("timing");t.add_argument("input",type=pathlib.Path)
    q=sub.add_parser("queries");q.add_argument("source",type=pathlib.Path);q.add_argument("native",type=pathlib.Path);q.add_argument("--official",type=pathlib.Path)
    n=sub.add_parser("negative-control");[n.add_argument(x,type=pathlib.Path) for x in ("inputs","native","attachment_native","attachment_wasm")]
    vt=sub.add_parser("verify-timing");vt.add_argument("paths",type=pathlib.Path,nargs=3)
    a=p.parse_args()
    if a.mode=="generate":generate(a.path,a.extended)
    elif a.mode=="rules":print(json.dumps(verify_rules(a.input,a.native)))
    elif a.mode=="pgn":print(json.dumps(verify_pgn(a.source,a.native,a.wasm)))
    elif a.mode=="attachments":print(json.dumps(verify_attachments(a.name,a.native,a.wasm)))
    elif a.mode=="timing":print(json.dumps(timing(a.input)))
    elif a.mode=="queries":print(json.dumps(verify_queries(a.source,a.native,a.official)))
    elif a.mode=="negative-control":print(json.dumps(verify_negatives(a.inputs,a.native,a.attachment_native,a.attachment_wasm)))
    elif a.mode=="verify-timing":print(json.dumps(verify_timing(a.paths)))
if __name__ == "__main__":
    main()
