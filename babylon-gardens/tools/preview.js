// node tools/preview.js views.json outdir  — renders stills for given views [{name,pos,target,fov,t}] or {name, at: t}
const {chromium}=require('playwright');const serve=require('./serve');const fs=require('fs');const path=require('path');
(async()=>{
  const views=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const out=process.argv[3]||'/tmp/claude-0/s/256094680244/scratchpad/prev';fs.mkdirSync(out,{recursive:true});
  const w=+(process.env.W||1280),h=+(process.env.H||536);
  const s=await serve(+(process.env.PORT||8124));const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog','--disable-gpu-process-crash-limit']});
  const p=await b.newPage({viewport:{width:w,height:h}});
  p.on('console',m=>{const t=m.text();if(!/GPU stall|GL Driver/.test(t))console.log('C:',t)});p.on('pageerror',e=>console.log('ERR:',e.message));
  let t0=Date.now();await p.goto(`http://localhost:${process.env.PORT||8124}/src/index.html?w=${w}&h=${h}`);await p.waitForFunction('window.ready===true',null,{timeout:600000});
  console.log('load',(Date.now()-t0)/1000,'s');
  for(const v of views){t0=Date.now();
    if(v.at!==undefined) await p.evaluate(t=>window.renderAt(t),v.at); else await p.evaluate(o=>window.renderView(o),v);
    const u=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',0.92));
    fs.writeFileSync(path.join(out,v.name+'.jpg'),Buffer.from(u.split(',')[1],'base64'));
    console.log(v.name,(Date.now()-t0)/1000,'s',JSON.stringify(await p.evaluate('stats()')));}
  await b.close();s.close();})();
