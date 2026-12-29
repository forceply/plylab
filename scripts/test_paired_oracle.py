#!/usr/bin/env python3
"""Prove the observed missing-rating normalization cannot conceal other facts."""
import pathlib,tempfile
from paired_native import independent
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)
 common='[Event "Synthetic"]\n[Site "PlyLab"]\n[Date "2026.12.29"]\n[Round "1"]\n[White "Alpha"]\n[Black "Beta"]\n[Result "*"]\n'
 def case(name,extra='',move='1. e4 e5 *',header=common):
  f=p/name;f.write_text(header+extra+'\n'+move+'\n');return f
 def canonical(f):
  r=independent(f,normalize_source_ratings=True);return r['sha256'],r['missing_rating_markers']
 plain=case('plain.pgn')
 unknown=case('unknown.pgn','[WhiteElo "?"]\n[BlackElo "?"]\n')
 assert canonical(unknown)==(canonical(plain)[0],{'WhiteElo':1,'BlackElo':1})
 for name,extra,move,header in [
  ('numeric.pgn','[WhiteElo "2450"]\n','1. e4 e5 *',common),
  ('zero.pgn','[WhiteElo "0"]\n','1. e4 e5 *',common),
  ('other.pgn','[SomeOtherTag "?"]\n','1. e4 e5 *',common),
  ('score.pgn','','1. e4 e5 1-0',common.replace('[Result "*"]','[Result "1-0"]')),
  ('move.pgn','','1. d4 d5 *',common),
  ('annotation.pgn','','1. e4 {note} e5 *',common),
 ]:
  assert canonical(case(name,extra,move,header))[0]!=canonical(plain)[0],name
 print('PASS: only two exact source Elo unknown markers normalize; numeric ratings including zero, other unknown tags, score, moves and annotations remain distinct')
