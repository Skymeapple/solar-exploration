const {chromium}=require('playwright');const serve=require('./serve');
(async()=>{const s=await serve(8123);const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('console',m=>console.log('C:',m.text()));
await p.goto('http://localhost:8123/src/test.html');await p.waitForFunction('window.go');
console.log(await p.evaluate('info()'));for(let i=0;i<3;i++)console.log(await p.evaluate('go()'));
const t=Date.now();const u=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));console.log('png',Date.now()-t,u.length);
await b.close();s.close();})();
