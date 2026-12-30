import fs from 'node:fs/promises';
import { parseExperimentalChessComRoom, parsePartialChessComRoom } from 'plyresults';
const fixture = JSON.parse(await fs.readFile(process.argv[2], 'utf8'));
const output = fixture.cases.map(c => {
  const bytes = new TextEncoder().encode(JSON.stringify(c.room));
  let strict_error = null;
  try { parseExperimentalChessComRoom(bytes, {}, c.limits); }
  catch(e) { if(typeof e.code !== 'string') throw e; strict_error = e.code; }
  let partial;
  try { partial = {ok: parsePartialChessComRoom(bytes, c.limits, c.scope)}; }
  catch(e) { if(typeof e.code !== 'string') throw e; partial = {error: e.code}; }
  return {id:c.id,strict_error,partial};
});
console.log(JSON.stringify(output));
