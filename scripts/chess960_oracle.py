#!/usr/bin/env python3
"""Exhaustive mathematical starts and finite castle topology, independent public API oracle."""
import argparse
import hashlib
import itertools
import copy
import tempfile
import json
from collections import Counter
from pathlib import Path

import chess
from adversarial_oracle import fen, verify_rules, verify_pgn

FILES = "abcdefgh"
ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures/external/cozy-chess"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def start_row(index):
    """Scharnagl enumeration: two opposite bishops, queen, knight pair, RKR."""
    n = index
    back = [""] * 8
    light, n = n % 4, n // 4
    dark, n = n % 4, n // 4
    back[1 + 2 * light] = "B"
    back[2 * dark] = "B"
    empty = [i for i, piece in enumerate(back) if not piece]
    queen, n = n % 6, n // 6
    back[empty[queen]] = "Q"
    empty = [i for i, piece in enumerate(back) if not piece]
    pair = list(itertools.combinations(range(5), 2))[n]
    for i in pair:
        back[empty[i]] = "N"
    for i, piece in zip((i for i, p in enumerate(back) if not p), "RKR"):
        back[i] = piece
    rights = "".join(FILES[i].upper() for i in reversed(range(8)) if back[i] == "R")
    rank = "".join(back)
    return f"{rank.lower()}/pppppppp/8/8/8/8/PPPPPPPP/{rank} w {rights}{rights.lower()} - 0 1"


def castle_board(k, r, color, obstacle=None, attacker=None):
    """Finite topology constructed from coordinates, not a move generator."""
    b = chess.Board(None, chess960=True)
    own_rank, far_rank = (0, 7) if color else (7, 0)
    b.set_piece_at(chess.square(k, own_rank), chess.Piece(chess.KING, color))
    rook = chess.square(r, own_rank)
    b.set_piece_at(rook, chess.Piece(chess.ROOK, color))
    enemy_king = next(f for f in range(8) if f != r and f != attacker)
    b.set_piece_at(chess.square(enemy_king, far_rank), chess.Piece(chess.KING, not color))
    if obstacle is not None:
        b.set_piece_at(chess.square(obstacle, own_rank), chess.Piece(chess.KNIGHT, color))
    if attacker is not None:
        b.set_piece_at(chess.square(attacker, far_rank), chess.Piece(chess.ROOK, not color))
    b.castling_rights = chess.BB_SQUARES[rook]
    b.turn = color
    return b


def span(a, b):
    return set(range(min(a, b), max(a, b) + 1))


def add(rows, ident, board, group, castle_expected=None, **detail):
    assert board.is_valid(), (ident, board.fen(shredder=True), board.status())
    castles = sorted(board.uci(m, chess960=True) for m in board.legal_moves if board.is_castling(m))
    if castle_expected is not None:
        assert bool(castles) == castle_expected, (ident, castles)
    rows.append({"id": ident, "fen": fen(board), "chess960": True, "group": group,
                 "oracle_castles": castles, **detail})
    return castles


def generate(receipt):
    meta = json.loads((FIXTURE / "SOURCE.json").read_text())
    raw = (FIXTURE / "chess960_start_positions.sfens").read_bytes()
    assert len(raw) == meta["source_bytes"] and digest(raw) == meta["source_sha256"]
    assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == meta["source_git_blob_sha1"]
    assert digest((FIXTURE / "LICENSE").read_bytes()) == meta["license_sha256"]
    starts = raw.decode("ascii").splitlines()
    assert len(starts) == len(set(starts)) == 960
    rows, pgn = [], []
    for index, external in enumerate(starts):
        mathematical = start_row(index)
        assert mathematical == external, (index, mathematical, external)
        board = chess.Board.from_chess960_pos(index)
        assert fen(board) == mathematical
        for convention, sf in (("shredder", mathematical), ("xfen", board.fen(shredder=False, en_passant="fen"))):
            parsed = chess.Board(sf, chess960=True)
            assert fen(parsed) == mathematical and parsed.chess960_pos() == index
            rows.append({"id": f"start-{index:03d}-{convention}", "fen": sf, "chess960": True,
                         "group": "all960-" + convention, "index": index,
                         "oracle_castles": sorted(board.uci(m, chess960=True) for m in board.legal_moves if board.is_castling(m))})
    topology = Counter()
    # Any K/R pair has exactly one legal castle on an otherwise empty safe rank.
    for color in (True, False):
        for k in range(1, 7):
            for r in range(8):
                if k == r:
                    continue
                side = "short" if r > k else "long"
                kt, rt = (6, 5) if r > k else (2, 3)
                prefix = f"{'white' if color else 'black'}-{FILES[k]}-{FILES[r]}-{side}"
                facts = {"color": "white" if color else "black", "king": FILES[k],
                         "rook": FILES[r], "king_target": FILES[kt], "rook_target": FILES[rt],
                         "stationary_king": k == kt, "stationary_rook": r == rt,
                         "swap": k == rt and r == kt, "king_crosses_rook": r in span(k, kt),
                         "rook_crosses_king": k in span(r, rt)}
                for fact in ("stationary_king", "stationary_rook", "swap", "king_crosses_rook", "rook_crosses_king"):
                    topology[fact] += int(facts[fact])
                b = castle_board(k, r, color)
                casts = add(rows, prefix + "-clear", b, "clear-castle", True, **facts)
                assert len(casts) == 1
                mv = b.parse_uci(casts[0])
                assert b.san(mv) == ("O-O" if side == "short" else "O-O-O")
                next_board = b.copy(stack=False)
                next_board.push(mv)
                own_rank = 0 if color else 7
                assert next_board.piece_at(chess.square(kt, own_rank)) == chess.Piece(chess.KING, color)
                assert next_board.piece_at(chess.square(rt, own_rank)) == chess.Piece(chess.ROOK, color)
                assert not next_board.has_castling_rights(color)
                # Both rights encodings are tested for actual typed PGN roundtrip.
                for convention, sf in (("shredder", fen(b)), ("xfen", b.fen(shredder=False, en_passant="fen"))):
                    ident = prefix + "-" + convention
                    tags = [("Event", ident), ("Site", "PlyLab"), ("Date", "????.??.??"),
                            ("Round", "1"), ("White", "Synthetic"), ("Black", "Synthetic"),
                            ("Result", "*"), ("SetUp", "1"), ("Variant", "Chess960"), ("FEN", sf)]
                    number = "1." if color else "1..."
                    pgn.append("\n".join(f'[{a} "{v}"]' for a, v in tags) + f"\n\n{number} {b.san(mv)} *\n")
                # A blocker on either required path (not either origin) must forbid it.
                for f in sorted((span(k, kt) | span(r, rt)) - {k, r}):
                    b = castle_board(k, r, color, obstacle=f)
                    add(rows, prefix + "-blocked-" + FILES[f], b, "blocked-castle", False, **facts)
                # Any attacked king transit square, including start and destination, must forbid it.
                # A rook on the far rank attacks vertically; no arbitrary chess-engine implementation.
                for f in sorted(span(k, kt)):
                    b = castle_board(k, r, color, attacker=f)
                    add(rows, prefix + "-attacked-" + FILES[f], b, "attacked-castle", False, **facts)
    assert all(topology[k] for k in ("stationary_king", "stationary_rook", "swap", "king_crosses_rook", "rook_crosses_king"))
    assert len(pgn) == 168
    assert len(rows) == len({r["id"] for r in rows})
    (receipt / "rules.json").write_text(json.dumps(rows, separators=(",", ":")) + "\n")
    (receipt / "castles.pgn").write_text("\n".join(pgn), encoding="utf-8")
    summary = {"external_fixture_sha256": digest(raw), "exact_mathematical_starts": 960,
               "groups": dict(Counter(r["group"] for r in rows)), "topology": dict(topology),
               "pgn_games": len(pgn), "input_sha256": digest((receipt / "rules.json").read_bytes()),
               "pgn_sha256": digest((receipt / "castles.pgn").read_bytes())}
    print(json.dumps(summary, indent=2))


def verify(receipt):
    cases = json.loads((receipt / "rules.json").read_text())
    native = json.loads((receipt / "rules-native.json").read_text())
    assert [c["id"] for c in cases] == [n["id"] for n in native]
    # Reuse the independently verified full SAN/UCI/move-word/FEN/check contract,
    # including normalization of equivalent castling-right spellings.
    result = verify_rules(receipt / "rules.json", receipt / "rules-native.json")
    for c, n in zip(cases, native):
        b = chess.Board(c["fen"], chess960=True)
        got_castles = sorted(x["uci"] for x in n["moves"] if b.is_castling(b.parse_uci(x["uci"])))
        assert got_castles == c["oracle_castles"], (c["id"], got_castles, c["oracle_castles"])
    for i in range(960):
        a, b = native[2*i:2*i+2]
        assert a["source"] == b["source"] and a["moves"] == b["moves"], ("rights-convention", i)
    result["all960_convention_equivalence"] = 960
    result["groups"] = dict(Counter(c["group"] for c in cases))
    result["actual_clear_castles"] = sum(len(c["oracle_castles"]) for c in cases if c["group"] == "clear-castle")
    result["pgn"] = verify_pgn(receipt / "castles.pgn", receipt / "castles-native.pgn", receipt / "castles-wasm.pgn")
    # A one-bit normalized move-word change must be independently detected.
    index = next(i for i, n in enumerate(native) if n["moves"])
    with tempfile.TemporaryDirectory(prefix="plylab-chess960-negative-") as directory:
        case_path, output_path = (Path(directory) / n for n in ("case.json", "native.json"))
        case_path.write_text(json.dumps([cases[index]]))
        output_path.write_text(json.dumps([native[index]]))
        verify_rules(case_path, output_path)
        altered = copy.deepcopy(native[index])
        altered["moves"][0]["word"] ^= 1
        output_path.write_text(json.dumps([altered]))
        try:
            verify_rules(case_path, output_path)
        except AssertionError:
            result["negative_control_move_word"] = True
        else:
            raise AssertionError("planted move-word corruption was not detected")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("generate", "verify"))
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    (generate if args.action == "generate" else verify)(args.receipt)
