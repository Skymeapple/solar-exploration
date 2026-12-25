// node render.mjs --out frames [--frames 0-359 | 12,40] [--w 1920 --h 1080 --n 8] [--part i/k]; existing frames are skipped.
import {createServer} from 'node:http';import {readFile,writeFile,mkdir,access,rename} from 'node:fs/promises';import {dirname,join,extname,normalize} from 'node:path';import {fileURLToPath} from 'node:url';import {createRequire} from 'node:module';
const {chromium}=createRequire(import.meta.url)('playwright');
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1]},root=dirname(fileURLToPath(import.meta.url)),nm=process.env.FILM_MODULES||join(root,'node_modules');
const mime={'.html':'text/html','.js':'text/javascript','.json':'application/json','.woff2':'font/woff2'};
const srv=createServer(async(q,s)=>{const u=normalize(q.url.split('?')[0]);const f=u.startsWith('/three/')?join(nm,'three/build',u.slice(7)):u.startsWith('/fonts/')?join(nm,'@fontsource/spectral/files',u.slice(7)):join(root,u=='/'?'index.html':u);
 try{const b=await readFile(f);s.writeHead(200,{'content-type':mime[extname(f)]||'application/octet-stream'});s.end(b)}catch{s.writeHead(404);s.end()}}).listen(0,'127.0.0.1');await new Promise(f=>srv.once('listening',f));
const W=+arg('w',1920),H=+arg('h',1080),out=arg('out','frames'),spec=arg('frames','0-359');await mkdir(out,{recursive:true});
let fr=spec.split(',').flatMap(s=>{const[a,b]=s.split('-').map(Number);return b===undefined?[a]:Array.from({length:b-a+1},(_,i)=>a+i)});const[pi,pk]=arg('part','0/1').split('/').map(Number);fr=fr.filter((_,i)=>i%pk==pi);
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const pg=await br.newPage({viewport:{width:W,height:H}});
pg.on('console',m=>{if(m.type()=='error'||m.type()=='warning'&&!/GPU stall|GL Driver/.test(m.text()))console.error(m.text().slice(0,3000))});pg.on('pageerror',e=>console.error('PAGE',e.message));pg.setDefaultTimeout(0);
await pg.goto(`http://127.0.0.1:${srv.address().port}/?w=${W}&h=${H}&n=${arg('n',8)}`);await pg.waitForFunction('window.ready',null,{timeout:180000});
for(const i of fr){const f=join(out,String(i).padStart(4,'0')+'.png');try{await access(f);continue}catch{}const t=Date.now();const st=await pg.evaluate(i=>{const s=window.frame(i);return s},i);await writeFile(f+'.tmp',Buffer.from(await pg.evaluate('window.grab()'),'base64'));await rename(f+'.tmp',f);console.log(i,((Date.now()-t)/1000).toFixed(1)+'s',JSON.stringify(st));}
await br.close();srv.close();
