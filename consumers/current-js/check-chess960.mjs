import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {Board,ensureZobristLoaded,ensureMagicTablesLoaded} from 'gigachess';
import {initialize,parse,serialize} from 'pgnvault';
const receipt=process.argv[2];
await ensureZobristLoaded();await ensureMagicTablesLoaded();
const cases=JSON.parse(await fs.readFile(path.join(receipt,'rules.json'),'utf8'));
const expected=JSON.parse(await fs.readFile(path.join(receipt,'rules-native.json'),'utf8'));
const rows=[];
function snapshot(b){
 const bytes=[...b.toBinary()],copy=Board.fromBinary(Uint8Array.from(bytes));
 assert.equal(copy.toFen(),b.toFen());assert.deepEqual([...copy.toBinary()],bytes);
 return {fen:b.toFen(),board96:bytes,check:b.inCheck()};
}
for(const c of cases){
 const b=Board.fromFenWithVariant(c.fen,'chess960'),moves=[];
 for(const word of b.legalMoves()){
  const san=b.toSan(word);assert.equal(b.parseSan(san),word,c.id);
  const next=b.clone();assert.equal(next.play(word),true,c.id);
  moves.push({uci:b.toUci(word),word,san,next:snapshot(next)});
 }
 moves.sort((a,b)=>a.uci<b.uci?-1:a.uci>b.uci?1:0);
 const row={id:c.id,source:snapshot(b),moves};assert.deepEqual(row,expected[rows.length],c.id);rows.push(row);
}
assert.equal(rows.length,expected.length);
await fs.writeFile(path.join(receipt,'rules-js.json'),JSON.stringify(rows));
const logicalLine=l=>({initial:l.initial_comments,moves:l.moves.map(n=>({word:n.word,before:n.annotation.before,after:n.annotation.after,nags:n.annotation.nags,alternatives:n.alternatives.map(logicalLine)}))});
await initialize();
const parsed=parse(await fs.readFile(path.join(receipt,'castles.pgn')));
const native=JSON.parse(await fs.readFile(path.join(receipt,'castles-native.json'),'utf8'));
assert.equal(parsed.games.length,native.length);
assert.equal(native.length,168);
const lines=parsed.games.map(g=>logicalLine(g.game.line));assert.deepEqual(lines,native);
const emitted=parsed.games.map(g=>serialize(g.game)).join('\n\n')+'\n';
await fs.writeFile(path.join(receipt,'castles-wasm.pgn'),emitted);
assert.deepEqual(parse(emitted).games.map(g=>logicalLine(g.game.line)),lines);
console.log(JSON.stringify({positions:rows.length,legalTransitions:rows.reduce((n,r)=>n+r.moves.length,0),exactBoard96:true,pgnGames:lines.length,exactTypedLines:true}));
