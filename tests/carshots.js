// VANTA GT car screenshots (3/4 front night, side, 3/4 front day, 3/4 rear, gameplay). One Chromium.
// Usage: node tests/carshots.js <outdir> [W H] [prefix]
const {chromium}=require(process.env.PW||'/usr/local/lib/pnpm/5/.pnpm/playwright-core@1.59.1/node_modules/playwright-core');
const fs=require('fs');
const OUTD=process.argv[2]||'/tmp/rs-shots',W=+process.argv[3]||1280,H=+process.argv[4]||720;
fs.mkdirSync(OUTD,{recursive:true});
const VCLOCK=()=>{let vt=0;const q=[];let tid=1;const timers=new Map();
 performance.now=()=>vt;
 window.requestAnimationFrame=cb=>{q.push(cb);return q.length};
 window.cancelAnimationFrame=()=>{};
 window.setTimeout=(f,ms,...a)=>{const id=tid++;timers.set(id,{f,a,at:vt+(+ms||0)});return id};
 window.clearTimeout=id=>timers.delete(id);
 window.setInterval=(f,ms,...a)=>{const id=tid++;const e={f,a,at:vt+(+ms||0),every:Math.max(1,+ms||1)};timers.set(id,e);return id};
 window.clearInterval=id=>timers.delete(id);
 window.__step=(n,ms)=>{for(let i=0;i<n;i++){vt+=ms||1000/60;for(const [id,t] of [...timers]){if(t.at<=vt){if(t.every)t.at+=t.every;else timers.delete(id);try{t.f(...t.a)}catch(e){console.error(e)}}}const cbs=q.splice(0);for(const cb of cbs)cb(vt)}}};
(async()=>{
  const b=await chromium.launch({
    executablePath:'/usr/bin/google-chrome',
    args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars']
  });
  const p=await b.newPage({viewport:{width:W,height:H}});
  const errs=[];p.on('pageerror',e=>errs.push(e.message));
  p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.addInitScript(VCLOCK);
  await p.addInitScript(()=>{try{
    localStorage.setItem('rd_best','48210');
    localStorage.setItem('rd_save',JSON.stringify({cr:1250,runs:9,skin:'gunmetal',skins:['gunmetal'],weapons:['pulse','spread','foam'],weapon:'pulse'}));
  }catch(e){}});
  await p.goto('http://127.0.0.1:8096/index.html?portal=none',{waitUntil:'domcontentloaded',timeout:120000});
  await p.waitForFunction(()=>window.__rd&&document.getElementById('go'),null,{timeout:60000});
  for(let i=0;i<180;i++){if(await p.evaluate(()=>__rd.x('CARMODEL'))!=='loading')break;await p.waitForTimeout(500)}console.log('carmodel',await p.evaluate(()=>__rd.x('CARMODEL')));
  await p.evaluate(()=>{
    const s=document.createElement('style');
    s.textContent=`#trl,#cap{display:none!important}#tc,#tb{display:none!important}#pop,#ann,#big,#bint{display:none!important}`;
    document.head.appendChild(s);
  });
  const X=c=>p.evaluate(c=>__rd.x(c),c);
  const run=async n=>{for(let i=0;i<n;i++){await p.evaluate(()=>window.__step(1,1000/30))}};
  const shot=async name=>{
    await p.screenshot({path:`${OUTD}/${name}.png`,timeout:120000});
    console.log('shot',name);
  };

  // Silence the FPS-adapter banner and keep FX on during screenshots.
  await X(`adapt=function(){}; popT=0; $('pop').style.opacity=0; $('pop').textContent='';`);

  const RESYNC=`
    (function(){
      const cz=-dist, E=ENVS[envIdx(dist)];
      for(const b of BLD){
        while(b.position.z>-dist+40)b.position.z-=560;
        while(b.position.z<-dist-520)b.position.z+=560;
        b.visible=E.id==='city';
      }
      let i=0;const n=PROPS.length||1;
      for(const pr of PROPS){propSet(pr, cz-8-(i/n)*PSPAN);i++}
      if(typeof LAMPS!=='undefined'){
        const lsp=(typeof LSP==='number')?LSP:40;
        for(let j=0;j<LAMPS.length;j++){
          const L=LAMPS[j];
          L.g.position.z=cz-20-j*lsp;
        }
      }
      wInit=false;hudW=0;
    })();
  `;
  const SET=(d,cu,wx)=>`
    if(st!=='play')start();
    clearObs();ceils=[];fxReset();if(typeof evtClear==='function')evtClear();
    if(boss){try{bossClear();S.remove(boss.g)}catch(e){}boss=null;$('bossb').style.display='none';$('bint').style.display='none';$('big').style.display='none'}
    dist=${d};nextZ=-dist-8000;introT=40;CU=${cu};if(typeof TOD!=='undefined'){/* worldTick will recompute from CU */}
    wInit=false;WX.k='${wx}';WX.next=999;
    P.x=0;P.y=0;P.vx=0;P.vy=0;P.mode='ground';upright();hp=MAXHP;invT=0;
    bossNext=dist+99999;EVT.t=999;EVT.cur=null;
    CAM.position.set(0,3.4,-dist+9.5);CAM.lookAt(0,1,-dist-12);
    window.__steer=0;window.__noThr=1;inp.thrust=false;inp.steer=0;fireHeld=false;
    $('ann').style.opacity=0; $('pop').style.opacity=0; popT=0;
    ${RESYNC}
  `;
  const cam=(back,height,fov,lookY,lookAhead)=>`
    CAM.position.set(P.x*0.4, ${height}+P.y*0.45, -dist+${back});
    CAM.lookAt(P.x, ${lookY}+P.y*0.45, -dist-${lookAhead});
    CAM.fov=${fov};CAM.updateProjectionMatrix();renderFrame();
  `;


  const PFX=process.argv[5]||'forza-car-';
  const hide=`$('hud')&&($('hud').style.visibility='hidden');`;
  const show=`$('hud')&&($('hud').style.visibility='');`;
  // 1) close-up 3/4 front, city night
  await X(SET(280,.234,'clear')+`window.__noThr=1;`);
  await run(20);
  await X(hide+`P.x=0;P.y=0;upright();CAR.position.set(0,0,-dist);CAR.updateMatrixWorld(true);
    CAM.position.set(-3.6,1.15,-dist-5.0);CAM.lookAt(0,.55,-dist-.3);CAM.fov=40;CAM.updateProjectionMatrix();renderFrame();`);
  await shot(PFX+'front-night');
  // 2) side profile, sunset
  await X(SET(2100,.73,'clear'));
  await run(20);
  await X(`P.x=0;P.y=0;upright();CAR.position.set(0,0,-dist);
    CAM.position.set(-7.2,1.0,-dist-.1);CAM.lookAt(0,.6,-dist-.1);CAM.fov=40;CAM.updateProjectionMatrix();renderFrame();`);
  await shot(PFX+'side');
  // 2b) front 3/4 and rear 3/4, daylight showroom angles
  await X(SET(2100,.62,'clear'));
  await run(20);
  await X(hide+`P.x=0;P.y=0;upright();CAR.position.set(0,0,-dist);
    CAM.position.set(-4.4,1.35,-dist-5.6);CAM.lookAt(0,.5,-dist-.2);CAM.fov=38;CAM.updateProjectionMatrix();renderFrame();`);
  await shot(PFX+'front-day');
  await X(`P.x=0;P.y=0;upright();CAR.position.set(0,0,-dist);
    CAM.position.set(4.6,1.5,-dist+5.8);CAM.lookAt(0,.55,-dist+.2);CAM.fov=38;CAM.updateProjectionMatrix();renderFrame();`);
  await shot(PFX+'rear');
  // 3) gameplay, chase cam, city night with thrust
  await X(show+SET(600,.25,'clear')+`window.__noThr=0;`);
  await run(30);
  await X(cam(8.2,3.15,55,1.15,12));
  await shot(PFX+'gameplay');
  await X(`window.__tri=(function(){let t=0,m=0;CAR.traverse(o=>{let v=true;for(let q=o;q;q=q.parent)if(!q.visible)v=false;if(o.isMesh&&v){m++;const g=o.geometry;t+=(g.index?g.index.count:g.attributes.position.count)/3}});return {tris:Math.round(t),meshes:m}})()`);const tri=await p.evaluate(()=>window.__tri);
  console.log('car',JSON.stringify(tri));
  console.log('errors',errs.length?errs.slice(0,8):'none');
  await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
