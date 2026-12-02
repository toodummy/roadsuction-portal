// Feature screenshots with the trailer's virtual clock. Sequential, one Chromium.
// Usage: node tests/shots.js <outdir> [W H]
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

  // --- ramp jump: countryside day, mid-air just after the lip, no full flip ---
  await X(SET(2100,.79,'clear')+`
    {const R0=Math.random,q=[.35];Math.random=()=>q.length?q.shift():R0();
     spawn(-dist-22);Math.random=R0;nextZ=-dist-8000;}
    window.__noThr=0;
  `);
  await run(2);
  const rampState=await X(`
    let n=0,max=50;
    while(n<max){window.__step(1,1000/30);n++;
      if(P.mode==='air'&&P.y>2.0)break;
    }
    // slight nose-up, not a full flip
    P.pitch=P.pT=0.32;P.roll=P.rT=0;
    window.__step(5,1000/30);
    ({n,mode:P.mode,y:+P.y.toFixed(2),pitch:+P.pitch.toFixed(2),dist:+dist.toFixed(1)});
  `);
  console.log('ramp state',JSON.stringify(rampState));
  await X(cam(8.8, 3.6, 52, 1.4, 10));
  await shot('ramp-jump');

  // --- rival TURBO NOODLE, side-by-side, city night with buildings ---
  await X(SET(280,.234,'clear')+`
    evtStart('rival');
    if(EVT.rival){
      EVT.rival.x=2.3;EVT.rival.rz=-10;EVT.rival.phase='lead';EVT.rival.hp=99999;EVT.rival.y=0;
      EVT.rival.m.position.set(2.3,0,-dist+EVT.rival.rz);
    }
    P.x=-1.5;P.mode='ground';P.y=0;upright();
    window.__noThr=1;nextZ=-dist-8000;
    $('ann').style.opacity=1;
  `);
  await run(16);
  await X(`
    if(EVT.rival){EVT.rival.x=2.3;EVT.rival.rz=-10;EVT.rival.y=0;EVT.rival.m.position.set(2.3,0,-dist+EVT.rival.rz)}
    P.x=-1.5;P.y=0;P.mode='ground';upright();
    $('pop').style.opacity=0;
    `+cam(8.2, 3.15, 55, 1.15, 12));
  await shot('rival-turbo-noodle');

  // --- meteor shower: desert sunset, googly-eyed rocks in front of the car ---
  await X(SET(3600,.96,'clear')+`
    evtStart('meteor');if(EVT.cur)EVT.cur.sp=0;
    for(const r of EVT.rocks){S.remove(r.m);if(r.sh)S.remove(r.sh)}EVT.rocks=[];
    const spots=[[-2.2,3.6,12],[1.6,4.0,11],[0.1,5.8,16],[-3.4,4.8,15],[2.8,3.4,17],[-0.6,7.2,14],[3.6,6.0,20]];
    for(const [x,y,ahead] of spots){
      const z=-dist-ahead;
      const m=new THREE.Group(),rk=new THREE.Mesh(rockG,rockM);m.add(rk);
      for(const s of[-1,1]){const e=gEye(.22);e.position.set(s*.32,.25,.72);m.add(e)}
      m.position.set(x,y,z);S.add(m);
      const sh=new THREE.Mesh(shadowG,new THREE.MeshBasicMaterial({color:0xffb347,transparent:true,opacity:.7,side:THREE.DoubleSide,depthWrite:false,blending:THREE.AdditiveBlending}));
      sh.rotation.x=-Math.PI/2;sh.position.set(x,.06,z);S.add(sh);
      EVT.rocks.push({m,rk,sh,x,y,z,vy:0,landed:false,spin:.8,dead:false});
    }
    P.x=0;window.__noThr=1;nextZ=-dist-8000;$('ann').style.opacity=1;
  `);
  await run(8);
  await X(`
    $('pop').style.opacity=0;
    `+cam(7.2, 2.9, 54, 1.4, 11));
  await shot('meteor-shower');

  // --- boss Mama Kaiju, snowy mountains, face visible, new car in the foreground ---
  await X(SET(7200,.79,'snow')+`
    RUN.w='spread';AMMO.spread=60;
    startBoss('kaiju');
    if(boss){
      boss.t=8;boss.rz=-17;if(boss.home!=null)boss.home=-17;
      boss.g.position.set(0, 0, -dist+boss.rz);
    }
    $('bint').style.display='none';$('big').style.display='none';
    P.x=0;P.mode='ground';P.y=0;window.__noThr=1;nextZ=-dist-8000;
  `);
  await run(16);
  await X(`
    if(boss){boss.rz=-17;boss.g.position.set(boss.x||0,0,-dist+boss.rz)}
    $('bint').style.display='none';$('ann').style.opacity=0;$('pop').style.opacity=0;
    CAM.position.set(P.x*0.3, 3.6, -dist+10.5);
    CAM.lookAt(0, 4.2, -dist-16);
    CAM.fov=48;CAM.updateProjectionMatrix();renderFrame();
  `);
  await shot('boss-mama-kaiju');

  console.log('errors',errs.length?errs.slice(0,8):'none');
  await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
