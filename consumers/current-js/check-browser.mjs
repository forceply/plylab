import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import http from 'node:http';
import {build} from 'esbuild';
import {chromium,webkit} from 'playwright';
const [root,receipt,engine='chromium']=process.argv.slice(2);
const native=JSON.parse(await fs.readFile(path.join(receipt,'driver-wire.json'),'utf8'));
const consumer=path.join(root,'consumers/current-js');
const bundle=(await build({stdin:{contents:`import React from 'react';import {createRoot} from 'react-dom/client';import {Chessboard,useChessGame} from 'gigaboard';window.plylabMoves=[];function App(){const game=useChessGame();return React.createElement(Chessboard,{game,onMove:m=>window.plylabMoves.push(m)});}createRoot(document.getElementById('root')).render(React.createElement(App));`,resolveDir:consumer,loader:'js'},bundle:true,format:'esm',platform:'browser',write:false})).outputFiles[0].contents;
const mime={'.mjs':'text/javascript','.js':'text/javascript','.wasm':'application/wasm','.html':'text/html','.json':'application/json','.pgn':'text/plain'};
const server=http.createServer(async(req,res)=>{
 try{const u=new URL(req.url,'http://localhost'),p=decodeURIComponent(u.pathname);if(p==='/'){res.setHeader('Content-Type','text/html');return res.end('<html><body><div id="root" style="width:480px;height:480px"></div><script type="module" src="/app.js"></script></body></html>');}if(p==='/app.js'){res.setHeader('Content-Type','text/javascript');return res.end(bundle);}
 const base=p.startsWith('/node_modules/')?consumer:root;
 if(!p.startsWith('/node_modules/')&&!p.startsWith('/fixtures/')){res.statusCode=404;return res.end();}
 const file=path.resolve(base,'.'+p);assert(file.startsWith(base+path.sep));res.setHeader('Content-Type',mime[path.extname(file)]||'application/octet-stream');res.end(await fs.readFile(file));
 }catch{res.statusCode=404;res.end()}
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
const browser=await ({chromium,webkit})[engine].launch({headless:true,...(engine==='chromium'&&process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{})});
try{
 const page=await browser.newPage({viewport:{width:800,height:650}});const bad=[],errors=[];page.on('request',r=>{if(new URL(r.url()).origin!==origin)bad.push(r.url())});page.on('pageerror',e=>errors.push(e.message));
 await page.goto(origin);await page.getByRole('gridcell').first().waitFor();
 assert.equal(await page.getByRole('gridcell').count(),64);
 const e2=page.getByRole('gridcell',{name:/e2.*white pawn/i});assert.equal(await e2.count(),1);await e2.focus();await page.keyboard.press('ArrowUp');assert.match(await page.locator(':focus').getAttribute('aria-label'),/e3/i);
 await page.keyboard.press('ArrowDown');await page.waitForFunction(()=>/e2/i.test(document.activeElement?.getAttribute('aria-label')||''));
 await page.keyboard.press('Enter');await page.keyboard.press('ArrowUp');await page.waitForFunction(()=>/e3/i.test(document.activeElement?.getAttribute('aria-label')||''));
 await page.keyboard.press('ArrowUp');await page.waitForFunction(()=>/e4/i.test(document.activeElement?.getAttribute('aria-label')||''));await page.keyboard.press('Enter');
 await page.getByRole('gridcell',{name:/e4.*white pawn/i}).waitFor();
 assert.equal(await page.getByRole('gridcell',{name:/e2.*white pawn/i}).count(),0);
 const e7=page.getByRole('gridcell',{name:/e7.*black pawn/i});await page.keyboard.press('ArrowUp');await page.waitForFunction(()=>/e5/i.test(document.activeElement?.getAttribute('aria-label')||''));await page.keyboard.press('ArrowUp');await page.waitForFunction(()=>/e6/i.test(document.activeElement?.getAttribute('aria-label')||''));await page.keyboard.press('ArrowUp');await page.waitForFunction(()=>/e7/i.test(document.activeElement?.getAttribute('aria-label')||''));await page.keyboard.press('Enter');for(const square of ['e6','e5','e4']){await page.keyboard.press('ArrowDown');await page.waitForFunction(s=>(document.activeElement?.getAttribute('aria-label')||'').toLowerCase().includes(s),square);}await page.keyboard.press('Enter');
 assert.equal(await page.getByRole('gridcell',{name:/e7.*black pawn/i}).count(),1);assert.equal(await page.getByRole('gridcell',{name:/e4.*white pawn/i}).count(),1);assert.equal(await page.evaluate(()=>window.plylabMoves.length),1);

 const result=await page.evaluate(async ({wire,cbvault,plyresults})=>{
  const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('parity mismatch')};
  const {initialize,parse,serialize}=await import('/node_modules/pgnvault/pkg/web.js');
  await initialize(new URL('/node_modules/pgnvault/pkg/pgnvault_wasm_bg.wasm',location.href));
  const input=new Uint8Array(await (await fetch('/fixtures/cases/shared-pgn-rich-001.pgn')).arrayBuffer());
  const parsed=parse(input);eq(parsed.games.map(g=>g.game.line.moves.map(n=>n.word)),wire.map(g=>g.words));
  const pgn=parsed.games.map(g=>serialize(g.game)).join('\n\n')+'\n';
  const {openFiles}=await import('/node_modules/cbvault/browser.mjs');const output=[];
  for(const f of cbvault){const [dir,primary]=f.format.split('/');const names=dir==='classic'?['fixture.cbh','fixture.cbg','fixture.cba','fixture.cbp','fixture.cbt','fixture.cbc','fixture.cbs']:['fixture.2cbh','fixture.2cbg','fixture.2lid'];
   const files=await Promise.all(names.map(async n=>new File([await (await fetch('/fixtures/imported/cbvault/'+dir+'/'+n)).arrayBuffer()],n)));
   const db=await openFiles(primary,files);try{eq([...await db.getMoves(1)],f.words);eq(await db.getPgn(1),f.pgn);const p=await db.queryFirstPage([{kind:'position',board96:wire[0].steps[1].board96,all_variations:false}],25);eq(Number(p.total),1);eq([...p.ids],[1]);output.push(f.format);}finally{db.close();}
  }
  const r=await import('/node_modules/plyresults/pkg/web.js');await r.init(new URL('/node_modules/plyresults/pkg/plyresults_bg.wasm',location.href));
  const bytes=new Uint8Array(await(await fetch('/fixtures/imported/plyresults/starting-list-individual.xlsx')).arrayBuffer());
  const rows=r.parseXlsxStartingList(bytes).rows.map(x=>[x.start_no,x.name,x.rating,x.fide_id]);eq(rows,plyresults.rows);
  let code;try{r.parseXlsxAuto(new Uint8Array(await(await fetch('/fixtures/imported/plyresults/adv-truncated-zip.bin')).arrayBuffer()));}catch(e){code=e.code;}eq(code,plyresults.invalid_code);
  return {pgn,cbvault:output,plyresults:{rows,invalid_code:code}};
 },native);
 await fs.writeFile(path.join(receipt,'browser-'+engine+'-export.pgn'),result.pgn);
 assert.deepEqual(bad,[]);assert.deepEqual(errors,[]);
 console.log(JSON.stringify({status:'PASS',engine,version:browser.version(),grid_cells:64,keyboard_focus:true,legal_keyboard_move:true,illegal_keyboard_move_rejected:true,cbvault:result.cbvault,plyresults:result.plyresults,no_external_requests:true,errors}));
}finally{await browser.close();server.close();}
