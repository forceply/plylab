#!/usr/bin/env python3
"""Six paired, alternating published-cohort workflow trials on one verified 25K corpus.
Separate independent PGN oracle uses public python-chess API, not production fallback.
"""
import argparse,hashlib,json,math,os,pathlib,platform,statistics,subprocess,time,sys
import chess.pgn
if not __debug__:raise RuntimeError('assertions disabled')
ROOT=pathlib.Path(__file__).resolve().parents[1]
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def independent(p, normalize_source_ratings=False):
 from collections import Counter
 missing=Counter()
 h=hashlib.sha256();games=plies=0
 def node(n):
  return [n.move.uci(),n.comment,n.starting_comment,sorted(n.nags),[node(v) for v in n.variations]]
 with p.open(encoding='utf-8') as f:
  while (g:=chess.pgn.read_game(f)) is not None:
   assert not g.errors,(games,g.errors);games+=1;plies+=sum(1 for _ in g.mainline_moves())
   # Logical header facts and complete variation/comment/NAG tree, unordered tags.
   headers=dict(g.headers)
   if normalize_source_ratings:
    for key in ('WhiteElo','BlackElo'):
     if headers.get(key)=='?':
      missing[key]+=1
      del headers[key]
   b=json.dumps([headers,g.comment,[node(v) for v in g.variations]],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
   h.update(len(b).to_bytes(8,'little'));h.update(b)
 r={'games':games,'plies':plies,'sha256':h.hexdigest()}
 if normalize_source_ratings:r['missing_rating_markers']=dict(missing)
 return r
def compare_independent(a,b):
 from itertools import zip_longest
 from collections import Counter
 def tree(n):
  return [n.move.uci(),n.comment,n.starting_comment,sorted(n.nags),[tree(v) for v in n.variations]]
 def read(p):
  with p.open(encoding='utf-8') as f:
   while (g:=chess.pgn.read_game(f)) is not None:
    assert not g.errors
    yield dict(g.headers),[g.comment,[tree(n) for n in g.variations]]
 fields=Counter();first_fields={};tree_n=0;first_tree=None;n=0
 for index,(x,y) in enumerate(zip_longest(read(a),read(b)),1):
  assert x is not None and y is not None,'record count mismatch';n+=1
  for k in sorted(x[0].keys()|y[0].keys()):
   if x[0].get(k)!=y[0].get(k):
    fields[k]+=1
    if k not in first_fields:first_fields[k]={'record':index,'source':x[0].get(k),'export':y[0].get(k)}
  if x[1]!=y[1]:
   tree_n+=1
   if first_tree is None:first_tree={'record':index,'source':x[1],'export':y[1]}
 return {'games':n,'header_differences':dict(fields),'first_header_examples':first_fields,'tree_differences':tree_n,'first_tree':first_tree}
def summarize(ratios):
 logs=[math.log(v) for v in ratios];m=statistics.mean(logs);s=statistics.stdev(logs)/math.sqrt(len(logs));t=2.571
 return {'geo_speedup':math.exp(m),'ci95':[math.exp(m-t*s),math.exp(m+t*s)],'paired_samples':ratios}
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('previous',type=pathlib.Path);p.add_argument('current',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--diagnostic',action='store_true');a=p.parse_args()
 assert a.input.stat().st_size==19039121 and digest(a.input)=='faedd63d0ab81187c32216e5095e1d9f448fdd4af98931d76db8c7e2b3ad16ea'
 assert a.out.is_dir() and not (a.out/'raw.jsonl').exists()
 raw_source=independent(a.input)
 if a.diagnostic:orig=raw_source;missing={}
 else:
  assert raw_source['sha256']=='ddd1b55b74c917902d2002bcd73ebae0377a116e4dfa30808e8a77b02fa1e616'
  orig=independent(a.input,normalize_source_ratings=True);missing=orig.pop('missing_rating_markers')
  assert missing=={'BlackElo':34,'WhiteElo':18},missing
  assert orig['sha256']=='4aa28f9e549ed2de72f919ee77d44f46febe537fa3cc9a0bf5147ba3e80f053f'
 assert (orig['games'],orig['plies'])==(25000,1658987)
 arms={'previous':a.previous,'current':a.current};rows=[];oracle={}
 for block in range(1 if a.diagnostic else 6):
  for arm in (['previous','current'] if block%2==0 else ['current','previous']):
   stem=f'{block}-{arm}';db=a.out/(stem+'.pbyte');export=a.out/(stem+'.pgn');resources=a.out/(stem+'.time');raw=a.out/(stem+'.json')
   t=time.perf_counter_ns()
   with raw.open('xb') as f:subprocess.run(['/usr/bin/time','-o',str(resources),'-f','%U %S %M',str(arms[arm]),str(a.input),str(db),str(export)],stdout=f,check=True,timeout=180)
   wall=time.perf_counter_ns()-t;cpu_u,cpu_s,rss=resources.read_text().split();x=json.loads(raw.read_text());assert x['games']==orig['games'] and x['plies']==orig['plies'] and x['export_sha256']==digest(export)
   # Independently parse full first export from each arm; every later byte digest must match its own independent first result.
   if arm not in oracle:
    oracle[arm]={'tree':independent(export),'export_sha256':x['export_sha256']}
    if a.diagnostic:
     oracle[arm]['source_diff']=compare_independent(a.input,export)
    else:assert oracle[arm]['tree']==orig,(arm,oracle[arm]['tree'],orig)
   else:assert x['export_sha256']==oracle[arm]['export_sha256'],arm
   x.update(arm=arm,block=block,wall_ns=wall,user_s=float(cpu_u),system_s=float(cpu_s),peak_rss_kib=int(rss),oracle=oracle[arm])
   rows.append(x)
   with (a.out/'raw.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
   for f in [db,db.with_name(db.name+'-lock')]+([] if a.diagnostic else [export]):
    if f.exists():f.unlink()
   print(stem,wall/1e9,flush=True)
 if a.diagnostic:
  cross=compare_independent(a.out/'0-previous.pgn',a.out/'0-current.pgn')
  result={'status':'DIAGNOSTIC_NOT_PERFORMANCE','source_oracle':orig,'arms':oracle,'cross_export_diff':cross,'typed_digest_equal':rows[0]['typed_game_sha256']==rows[1]['typed_game_sha256'],'export_sha256_equal':rows[0]['export_sha256']==rows[1]['export_sha256']}
  (a.out/'diagnostic.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='arms'}),flush=True);return
 ref=rows[0]
 for r in rows:
  for field in ['games','plies','input_sha256','typed_game_sha256','query','opening']:
   assert r[field]==ref[field],(field,r['arm'],r['block'])
 grouped={name:[r for r in rows if r['arm']==name] for name in arms}
 fields=list(ref['stage_ns'])
 metrics={}
 for k in fields+['wall_ns','user_s','system_s','peak_rss_kib','stored_bytes']:
  vals={name:[r['stage_ns'][k] if k in r['stage_ns'] else r[k] for r in rs] for name,rs in grouped.items()}
  metrics[k]={'median':{name:statistics.median(v) for name,v in vals.items()},**summarize([a/b for a,b in zip(vals['previous'],vals['current'])])} if min(vals['previous']+vals['current'])>0 else {'median':{name:statistics.median(v) for name,v in vals.items()},'ratios':'zero measurement'}
 for k in ref['samples'][0]:
  v={name:[statistics.median(s[k] for s in r['samples']) for r in rs] for name,rs in grouped.items()}
  metrics[k]={'median':{name:statistics.median(x) for name,x in v.items()},**summarize([a/b for a,b in zip(v['previous'],v['current'])])}
 receipt={'status':'PASS','suite_revision':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),'platform':platform.platform(),'cpu':platform.machine(),'rustc':subprocess.check_output(['rustc','+1.97.1','--version'],text=True).strip(),'actual_binaries':{k:digest(v) for k,v in arms.items()},'scope':'six paired alternating fresh Compact import + Balanced build + reopen/query + full owned digest + export/roundtrip; process wall includes explicit qualification parse/digests. OS page cache uncontrolled; per-stage timings separate. Warm query per-trial median of 15 samples. 25K only, no comparative external competitor claim.','input_raw_oracle':raw_source,'source_missing_rating_markers':missing,'input_canonical_oracle':orig,'output_oracle':oracle,'parity':{'typed_game_sha256':ref['typed_game_sha256'],'query':ref['query'],'opening':ref['opening']},'metrics':metrics,'raw_sha256':digest(a.out/'raw.jsonl')}
 (a.out/'summary.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print('PASS: all 12 actual workflow trials, full typed/parity and independent complete PGN trees')
if __name__=='__main__':main()
