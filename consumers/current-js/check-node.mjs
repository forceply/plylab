import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {Board} from 'gigachess';
import {initialize,parse,serialize} from 'pgnvault';
import {openPath} from 'cbvault/node';
import {parseXlsxStartingList,parseXlsxAuto} from 'plyresults';
import {createElement} from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {Chessboard,useChessGame} from 'gigaboard';
const [root,receipt]=process.argv.slice(2);const native=JSON.parse(await fs.readFile(path.join(receipt,'driver-wire.json'),'utf8'));
const input=await fs.readFile(path.join(root,'fixtures/cases/shared-pgn-rich-001.pgn'));
await initialize();const parsed=parse(input);
assert.equal(parsed.games.length,3);
const wire=[];
for(const [i,g] of parsed.games.entries()){
 const words=g.game.line.moves.map(x=>x.word);assert.deepEqual(words,native.wire[i].words);
 const b=Board.fromFen(g.startFen);
 const steps=[{fen:b.toFen(),board96:[...b.toBinary()]}];
 for(const word of words){assert.equal(b.play(word),true);steps.push({fen:b.toFen(),board96:[...b.toBinary()]});}
 wire.push({words,steps});assert.deepEqual([...Board.fromBinary(b.toBinary()).toBinary()],[...b.toBinary()]);
 assert.deepEqual(steps,native.wire[i].steps);
}
const pgn=parsed.games.map(g=>serialize(g.game)).join('\n\n')+'\n';
await fs.writeFile(path.join(receipt,'wasm-export.pgn'),pgn);
const cb=[];
for(const [i,f] of native.cbvault.entries()){
 const db=await openPath(path.join(root,'fixtures/imported/cbvault',f.format));
 try{assert.deepEqual([...await db.getMoves(1)],f.words);const pgn=await db.getPgn(1);assert.equal(pgn,f.pgn);const b=Board.fromFen();b.play(1804);const page=await db.queryFirstPage([{kind:'position',board96:[...b.toBinary()],all_variations:false}],25);assert.equal(Number(page.total),1);assert.deepEqual([...page.ids],[1]);cb.push({format:f.format,words:f.words,pgn,ids:[1]});}finally{await db.close();}
}
const get=async f=>fs.readFile(path.join(root,'fixtures/imported/plyresults',f));
const table=parseXlsxStartingList(await get('starting-list-individual.xlsx'));
const rows=table.rows.map(r=>[r.start_no,r.name,r.rating,r.fide_id]);assert.deepEqual(rows,native.plyresults.rows);
let code;try{parseXlsxAuto(await get('adv-truncated-zip.bin'));}catch(e){code=e.code;}assert.equal(code,native.plyresults.invalid_code);
function Sample(){const game=useChessGame();return createElement(Chessboard,{game});}
const ssr=renderToStaticMarkup(createElement(Sample));assert.equal((ssr.match(/role="gridcell"/g)||[]).length,64);assert.match(ssr,/aria-label="[^"]*e2[^"]*white pawn/i);
const hash=createHash('sha256').update(pgn).digest('hex');console.log(JSON.stringify({status:'PASS',node:process.version,wire,cbvault:cb,plyresults:{rows,invalid_code:code},pgn_export_sha256:hash,ssr_cells:64}));
