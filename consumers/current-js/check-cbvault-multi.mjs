import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {openPath} from 'cbvault/node';
const [root,out]=process.argv.slice(2);
const native=JSON.parse(await fs.readFile(path.join(out,'native.json'),'utf8'));
for(const row of native){
 const file=path.join(root,row.group,row.family,'fixture.'+(row.family==='classic'?'cbh':'2cbh'));
 const db=await openPath(file);
 try {
  for(let id=1;id<=4;id++) assert.equal(await db.getPgn(id),row.games[id-1]);
  const batch=await db.importBatch(1,8);
  assert.deepEqual(batch.games.map(g=>g.id),[1,2,3,4]);
  assert.deepEqual(batch.games.map(g=>g.pgn),row.games);
  assert.equal(batch.deleted,row.group==='edge'?1:0);
  assert.equal(batch.nonGame,row.group==='edge'?1:0);
  assert.equal(batch.invalid,0);assert.equal(batch.scanned,row.group==='edge'?6:4);
  await assert.rejects(db.getPgn(0));
  await fs.writeFile(path.join(out,row.group+'-'+row.family+'.batch.json'),JSON.stringify(batch));
 }finally{await db.close();}
}
console.log('Native/WASM exact active PGN and explicit raw-slot counts PASS');

for (const [family,ext] of [['classic','cbh'],['modern','2cbh']]) {
  const file=path.join(root,'truncated',family,'fixture.'+ext);
  let db;
  await assert.rejects(async()=>{db=await openPath(file);await db.getPgn(4);},family+' truncated move record');
  if(db)await db.close();
}
