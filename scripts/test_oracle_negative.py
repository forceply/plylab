#!/usr/bin/env python3
import json,pathlib,subprocess,sys,tempfile
root=pathlib.Path(__file__).resolve().parents[1];fixture=root/'fixtures/cases/shared-pgn-rich-001.pgn';expected=root/'fixtures/cases/shared-pgn-rich-001.expected.json';native=pathlib.Path(sys.argv[1]);export=pathlib.Path(sys.argv[2]);d=json.loads(expected.read_text());d['expected_games'][0]['children'][0]['uci']='d2d4'
with tempfile.TemporaryDirectory() as temp:
 p=pathlib.Path(temp)/'wrong.json';p.write_text(json.dumps(d));r=subprocess.run([sys.executable,str(root/'scripts/independent_pgn_oracle.py'),str(fixture),str(p),str(export),str(native)],capture_output=True,text=True)
 if r.returncode==0 or 'AssertionError' not in r.stderr:raise RuntimeError('Planted wrong expected move was not rejected by independent oracle')
 print('PASS: negative independent oracle rejected planted incorrect move')
