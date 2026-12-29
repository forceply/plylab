#!/usr/bin/env python3
"""Separate public python-chess API oracle; no comparator source or production linkage."""
import hashlib,json,pathlib,sys,copy,io
import chess,chess.pgn,chess.polyglot
from independent_pgn_oracle import parse
from verify_current_identity import check
import subprocess,platform
if not __debug__:raise RuntimeError('assertions disabled')
root=pathlib.Path(__file__).resolve().parents[1]
out=pathlib.Path(sys.argv[1]);expected=json.loads((root/'fixtures/cases/shared-pgn-rich-001.expected.json').read_text())
native=json.loads((out/'driver-wire.json').read_text());node=json.loads((out/'node.json').read_text());small=json.loads((out/'independent.json').read_text())
assert small['status']=='PASS' and small['cohort']=='current-native-2026-12-29'
assert native['status']==node['status']=='PASS'
def word(b,offset,width):return int.from_bytes(bytes(b[offset:offset+width]),'little')
def verify_wire(wire):
 assert len(wire)==3
 for actual,g in zip(wire,expected['expected_games']):
  b=chess.Board();n=g;steps=actual['steps'];words=actual['words'];assert len(steps)==len(words)+1==5
  for i,step in enumerate(steps):
   assert b.fen(en_passant='fen')==step['fen']
   raw=step['board96'];assert len(raw)==96
   for piece in range(1,7):
    assert word(raw,(piece-1)*8,8)==int(b.pieces_mask(piece,chess.WHITE)|b.pieces_mask(piece,chess.BLACK))
   assert word(raw,48,8)==b.occupied_co[chess.BLACK] and word(raw,56,8)==b.occupied_co[chess.WHITE]
   assert raw[64:66]==[b.king(chess.BLACK),b.king(chess.WHITE)]
   assert raw[66:70]==[7,0,63,56] and raw[71]==15 and raw[70]==int(b.turn)
   assert raw[72]==(255 if b.ep_square is None else b.ep_square) and raw[73]==raw[78]==raw[79]==0
   assert word(raw,74,2)==b.halfmove_clock and word(raw,76,2)==b.fullmove_number
   assert word(raw,80,8)==chess.polyglot.zobrist_hash(b) and word(raw,88,8)==int(b.checkers_mask())
   if i<len(words):
    n=n['children'][0];m=chess.Move.from_uci(n['uci']);assert m in b.legal_moves and words[i]==m.from_square+64*m.to_square;b.push(m)
verify_wire(native['wire']);verify_wire(node['wire']);assert native['wire']==node['wire']
bad=copy.deepcopy(native['wire']);bad[0]['steps'][0]['board96'][80]^=1
try:verify_wire(bad)
except AssertionError:pass
else:raise AssertionError('independent Wire oracle accepted altered cached hash')
for path in [out/'wasm-export.pgn',*sorted(out.glob('browser-*-export.pgn'))]:
 assert parse(path)==expected['expected_games'],str(path)
manifest=json.loads((root/'fixtures/current-synthetic-fixtures.json').read_text())
for c in native['cbvault']:
 g=chess.pgn.read_game(io.StringIO(c['pgn']));assert not g.errors
 assert [m.uci() for m in g.mainline_moves()]==manifest['cbvault']['expected_uci']
 assert c['words']==manifest['cbvault']['expected_move2'] and c['ids']==[1]
assert node['cbvault']==native['cbvault']
assert native['native_pgn_resident_ids']==native['scid_witness_ids']==[0,1]
assert native['plyresults']==node['plyresults']=={'rows':manifest['plyresults']['expected_rows'],'invalid_code':manifest['plyresults']['expected_error']}
browser=[]
for p in sorted(out.glob('browser-*.json')):
 d=json.loads(p.read_text());assert d['status']=='PASS' and d['grid_cells']==64 and d['keyboard_focus'] and d['legal_keyboard_move'] and d['illegal_keyboard_move_rejected'] and d['no_external_requests'] and not d['errors'];browser.append(d['engine'])
if len(sys.argv)>2:assert sorted(browser)==sorted(sys.argv[2:]),browser
identity=check()
rev=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
dirty=bool(subprocess.check_output(['git','-C',str(root),'status','--porcelain','--untracked-files=normal'],text=True).strip())
receipt={'schema_version':2,'status':'PASS','suite_revision':rev,'suite_dirty':dirty,'evidence_disposition':'development-only-dirty-suite' if dirty else 'exact-suite-scoped-smoke','cohort':'current-native-and-js-2026-12-29','identity':identity,'environment':{'os':platform.system(),'arch':platform.machine(),'python':platform.python_version(),'oracle_chess':chess.__version__,'rustc':subprocess.check_output(['rustc','+1.97.1','--version'],text=True).strip(),'node':node['node'],'browser':browser},'coverage':{'checked_steps':15,'rich_pgn_games':3,'plybyte_native':True,'pgn_resident':True,'fresh_si4_projected':True,'classic_cbh_and_modern_2cbh':True,'native_node_pgn_semantics':True,'browser_pgn_semantics':browser,'plyresults_starting_list_and_corrupt_zip':True,'giga_board_ssr_cells':64,'browser_cells_focus_and_legal_illegal_input':browser,'negative_wire_cache':True,'unqualified':['full alternative native variants and generations','durability / comprehensive malformed / cross-platform large scale','native AT / actual screen reader','performance comparisons','candidate archive admission']},'command':'scripts/run_current_smoke.sh OUTPUT_DIR [chromium webkit]'}
(out/'current-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('PASS: independent full rich PGN trees, 15 exact Board96 states and Polyglot hashes, CB source moves, current lock identities')
