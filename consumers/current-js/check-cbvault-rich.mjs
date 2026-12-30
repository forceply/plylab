import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {openPath} from 'cbvault/node';
const [source,out]=process.argv.slice(2);
for(const row of JSON.parse(await fs.readFile(path.join(out,'native.json'),'utf8'))){
 const db=await openPath(path.join(source,row.name,'fixture.'+row.ext));
 try{
  for(let i=1;i<=row.games.length;i++)assert.equal(await db.getPgn(i),row.games[i-1]);
  const result=await db.importBatch(1,row.games.length);
  assert.equal(result.invalid,0);assert.deepEqual(result.games.map(g=>g.pgn),row.games);
  await fs.writeFile(path.join(out,row.name+'.batch.json'),JSON.stringify(result));
 }finally{await db.close();}
}
console.log('all rich annotated PGNs byte-identical native/WASM');
