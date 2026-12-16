// node tools/render.js <outdir> <w> <h> <workers> [shotFilter]
// Renders every shot with 0.5 s handles (except film start/end) at 24 fps as JPEG q95.
const {chromium}=require('playwright');const serve=require('./serve');const fs=require('fs');const path=require('path');
const FPS=24, H=0.5;
(async()=>{
  const out=process.argv[2], w=+process.argv[3], h=+process.argv[4], nW=+(process.argv[5]||2); const only=process.argv[6]?process.argv[6].split(',').map(Number):null;
  const s=await serve(8130);
  const page0Shots=JSON.parse(fs.readFileSync(path.join(__dirname,'shots.json'),'utf8'));
  const tasks=[];
  page0Shots.forEach((sh,i)=>{ if(only&&!only.includes(i))return; const a=i===0?sh.t0:sh.t0-H, b=i===page0Shots.length-1?sh.t1:sh.t1+H; const n=Math.round((b-a)*FPS);
    fs.mkdirSync(path.join(out,`shot${i}`),{recursive:true});
    for(let k=0;k<n;k++){const f=path.join(out,`shot${i}`,`f${String(k).padStart(4,'0')}.jpg`); if(!fs.existsSync(f)) tasks.push({i,t:a+k/FPS,f});}});
  console.log('tasks',tasks.length); const T0=Date.now(); let done=0;
  const worker=async(wi)=>{
    const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog','--disable-gpu-process-crash-limit']});
    const p=await b.newPage({viewport:{width:w,height:h}}); p.on('pageerror',e=>console.log('ERR',e.message));
    await p.goto(`http://localhost:8130/src/index.html?w=${w}&h=${h}`); await p.waitForFunction('window.ready===true',null,{timeout:600000});
    for(let j=wi;j<tasks.length;j+=nW){const k=tasks[j];
      await p.evaluate(([i,t])=>window.renderShot(i,t),[k.i,k.t]);
      const u=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/jpeg',0.95));
      fs.writeFileSync(k.f+'.tmp',Buffer.from(u.split(',')[1],'base64')); fs.renameSync(k.f+'.tmp',k.f);
      done++; if(done%24===0){const el=(Date.now()-T0)/1000;console.log(`${done}/${tasks.length} ${(el/done).toFixed(2)}s/f eta ${((tasks.length-done)*el/done/60).toFixed(1)}min`);}}
    await b.close();};
  await Promise.all([...Array(nW).keys()].map(worker)); s.close(); console.log('done',(Date.now()-T0)/1000);
})();
