// Rasterise build/*.svg to PNG with the installed Chromium.
const {chromium}=require('playwright'),fs=require('fs'),d=__dirname+'/build/';
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080}});
for(const f of fs.readdirSync(d).filter(f=>f.endsWith('.svg'))){await p.setContent('<style>*{margin:0}svg{display:block}</style>'+fs.readFileSync(d+f,'utf8'));await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:d+f.replace('.svg','.png'),omitBackground:true})}
await b.close()})();
