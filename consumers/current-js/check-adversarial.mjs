import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { Board, ensureZobristLoaded, ensureMagicTablesLoaded } from 'gigachess';
import { initialize, parse, serialize } from 'pgnvault';

const [root, receipt] = process.argv.slice(2);
await ensureZobristLoaded();
await ensureMagicTablesLoaded();
const cases = JSON.parse(await fs.readFile(path.join(receipt, 'rules.json'), 'utf8'));
const expected = JSON.parse(await fs.readFile(path.join(receipt, 'rules-native.json'), 'utf8'));
const rows = [];
function snapshot(b) {
  const bytes = [...b.toBinary()];
  const copy = Board.fromBinary(Uint8Array.from(bytes));
  assert.equal(copy.toFen(), b.toFen());
  assert.deepEqual([...copy.toBinary()], bytes);
  return { fen: b.toFen(), board96: bytes, check: b.inCheck() };
}
for (const c of cases) {
  const b = Board.fromFenWithVariant(c.fen, c.chess960 ? 'chess960' : 'standard');
  const moves = [];
  for (const word of b.legalMoves()) {
    const san = b.toSan(word);
    assert.equal(b.parseSan(san), word, c.id);
    const next = b.clone();
    assert.equal(next.play(word), true, c.id);
    moves.push({ uci: b.toUci(word), word, san, next: snapshot(next) });
  }
  moves.sort((a,b) => a.uci < b.uci ? -1 : a.uci > b.uci ? 1 : 0);
  rows.push({ id: c.id, source: snapshot(b), moves });
}
await fs.writeFile(path.join(receipt, 'rules-js.json'), JSON.stringify(rows));
for (let i=0; i<rows.length; i++) assert.deepEqual(rows[i], expected[i], rows[i].id);

const logicalLine = l => ({ initial: l.initial_comments, moves: l.moves.map(n => ({
  word: n.word, before: n.annotation.before, after: n.annotation.after,
  nags: n.annotation.nags, alternatives: n.alternatives.map(logicalLine)
}))});
await initialize();
const pgnReceipts = [];
for (const name of ['native-parity.pgn', 'checked-export-rich.pgn']) {
  const input = await fs.readFile(path.join(root, 'fixtures/imported/pgnvault', name));
  const native = JSON.parse(await fs.readFile(path.join(receipt, name + '.json'), 'utf8'));
  const parsed = parse(input);
  assert.equal(parsed.games.length, native.length, name);
  const lines = parsed.games.map(g => logicalLine(g.game.line));
  await fs.writeFile(path.join(receipt, name + '.wasm.json'), JSON.stringify(lines));
  assert.deepEqual(lines, native, name);
  const emitted = parsed.games.map(g => serialize(g.game)).join('\n\n') + '\n';
  await fs.writeFile(path.join(receipt, name + '.wasm.pgn'), emitted);
  assert.deepEqual(parse(emitted).games.map(g => logicalLine(g.game.line)), lines, name);
  pgnReceipts.push({name,games:lines.length});
}
console.log(JSON.stringify({positions:rows.length,legalTransitions:rows.reduce((n,r)=>n+r.moves.length,0), exactBoard96:true,pgnReceipts}));

if (process.argv.includes('--timing')) {
  const boards = cases.map(c => Board.fromFenWithVariant(c.fen, c.chess960 ? 'chess960' : 'standard'));
  const produce = () => boards.map(b => [...b.legalMoves()].map(w => b.toUci(w)).sort());
  const want = produce();
  const samples_ns = [];
  for (let i=0; i<7; i++) {
    const t = process.hrtime.bigint();
    const got = produce();
    samples_ns.push(Number(process.hrtime.bigint()-t));
    assert.deepEqual(got,want);
  }
  await fs.writeFile(path.join(receipt,'timing-js.json'),JSON.stringify({workload:'warm-legal-uci-set',samples_ns,moves:want}));
}
