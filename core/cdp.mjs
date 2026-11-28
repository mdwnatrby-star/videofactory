import {spawn} from 'node:child_process';
import fs from 'node:fs';
const [,, html, outDir, fps, dur, start='0', end='-1', stepArg='1'] = process.argv;
const port=9300+Math.floor(Math.random()*600);
const chrome=spawn(process.env.CHROME_BIN||'google-chrome',['--headless=new','--no-sandbox','--disable-gpu','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files','--hide-scrollbars','--force-device-scale-factor=1','--disable-background-timer-throttling',`--remote-debugging-port=${port}`,'--window-size=720,1280','--user-data-dir=/tmp/vf-chrome-'+port,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let wsUrl;
for(let i=0;i<60&&!wsUrl;i++){try{const j=await (await fetch(`http://127.0.0.1:${port}/json`)).json();const p=j.find(x=>x.type==='page');if(p)wsUrl=p.webSocketDebuggerUrl}catch{}await sleep(250)}
const ws=new WebSocket(wsUrl);await new Promise(r=>ws.onopen=r);
let id=0;const pend=new Map();const ev=[];
ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id&&pend.has(d.id)){pend.get(d.id)(d);pend.delete(d.id)}else ev.push(d)};
const send=(method,params={})=>new Promise(res=>{const i=++id;pend.set(i,res);ws.send(JSON.stringify({id:i,method,params}))});
await send('Page.enable');await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride',{width:720,height:1280,deviceScaleFactor:1,mobile:false});
await send('Page.navigate',{url:(html.startsWith('/')?'file://'+html:'file://'+process.cwd()+'/'+html)});
await sleep(800);
const r=await send('Runtime.evaluate',{expression:'window.ready',awaitPromise:true,returnByValue:true});
if(r.result?.exceptionDetails){console.error('ready error',JSON.stringify(r.result.exceptionDetails).slice(0,600));process.exit(2)}
fs.mkdirSync(outDir,{recursive:true});
const total=Math.round(parseFloat(dur)*parseFloat(fps));const s=parseInt(start),e=parseInt(end)<0?total:parseInt(end),step=parseInt(stepArg);
const t0=Date.now();
for(let f=s;f<e;f+=step){
  if(process.env.VF_RESUME&&fs.existsSync(`${outDir}/${String(f).padStart(5,'0')}.jpg`))continue;
  const t=f/parseFloat(fps);
  const ev1=await send('Runtime.evaluate',{expression:`render(${t})`,returnByValue:true});
  if(ev1.result?.exceptionDetails){console.error('render error at',f,ev1.result.exceptionDetails?.exception?.description||JSON.stringify(ev1.result.exceptionDetails));process.exit(3)}
  const sh=await send('Page.captureScreenshot',{format:'jpeg',quality:92});
  fs.writeFileSync(`${outDir}/${String(f).padStart(5,'0')}.jpg`,Buffer.from(sh.result.data,'base64'));
  if(f%48===0)console.log('frame',f,'/',total,((Date.now()-t0)/1000).toFixed(0)+'s');
}
console.log('done',((Date.now()-t0)/1000).toFixed(0)+'s');
{const q=await send('Runtime.evaluate',{expression:'JSON.stringify(window.QA||[])',returnByValue:true});fs.writeFileSync(outDir+'/_qa_'+s+'.json',q.result?.result?.value||'[]')}
ws.close();chrome.kill();process.exit(0);
