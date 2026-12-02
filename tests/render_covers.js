// Sequential cover-mode renderer (one Chromium page at a time).
// Usage: node tests/render_covers.js
// Writes /tmp/rend/land_cz090.png and /tmp/rend/port_cz145.png for assets/compose_covers.py
const {chromium}=require(process.env.PW||'/usr/local/lib/pnpm/5/.pnpm/playwright-core@1.59.1/node_modules/playwright-core');
const fs=require('fs');
const OUT=process.argv[2]||'/tmp/rend';
fs.mkdirSync(OUT,{recursive:true});
const JOBS=process.argv[3]?JSON.parse(process.argv[3]):[
  ['land_cz090',1920,1080,1,0.90],
  ['port_cz145',800,1200,1,1.45],
];
(async()=>{
  const b=await chromium.launch({
    executablePath:'/usr/bin/google-chrome',
    args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars']
  });
  for(const [n,w,h,d,cz] of JOBS){
    const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:d});
    await p.goto(`http://127.0.0.1:8096/index.html?cover=1&env=city&time=night&weather=clear&cz=${cz}`,{waitUntil:'domcontentloaded',timeout:120000});
    await p.addStyleTag({content:'#hud,#tb,#tc,#ann,#pop,#big,#bint,#ui,.dmgn,.bub,#bossb{display:none!important}'});
    await p.waitForTimeout(4500);
    await p.screenshot({path:`${OUT}/${n}.png`,timeout:120000});
    await p.close();
    console.log('ok',n,w+'x'+h,'cz='+cz);
  }
  await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
