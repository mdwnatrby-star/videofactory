// Shared helpers: math, easing, canvas utils, Arabic wrap, vector icons. Canvas is 720x1280 @ 24 fps by default.
const W=720,H=1280;
const clamp=(x,a=0,b=1)=>Math.min(Math.max(x,a),b);
const lerp=(a,b,x)=>a+(b-a)*x;
const E={lin:x=>clamp(x),out3:x=>1-Math.pow(1-clamp(x),3),inOut:x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},back:x=>{x=clamp(x);const c=1.70158;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},elastic:x=>{x=clamp(x);return x==0?0:x==1?1:Math.pow(2,-10*x)*Math.sin((x*10-.75)*(2*Math.PI/3))+1}};
function rng(s){return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296}}
function envAt(t){const f=Math.max(t,0)*FPS,i=Math.floor(f);const a=ENV[Math.min(i,ENV.length-1)]||0,b=ENV[Math.min(i+1,ENV.length-1)]||0;return a+(b-a)*(f-i)}
function loadImg(src){return new Promise((res,rej)=>{const i=new Image();i.onload=()=>res(i);i.onerror=()=>rej(new Error('img '+src));i.src=src})}
function mk(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
function wrapAr(ctx,txt,maxw){const out=[];let cur='';for(const w of txt.split(' ')){const t=cur?cur+' '+w:w;if(ctx.measureText(t).width<=maxw||!cur)cur=t;else{out.push(cur);cur=w}}out.push(cur);return out}
function rr(ctx,x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath()}
// vector icons drawn with Path2D (SVG path syntax) in a 100x100 box
const ICONS={
 passport:[['M25 8h50a6 6 0 0 1 6 6v72a6 6 0 0 1-6 6H25a6 6 0 0 1-6-6V14a6 6 0 0 1 6-6z','fill'],['M50 30a16 16 0 1 0 .01 0zM34 50h32M50 30v32M40 34q10 16 0 32M60 34q-10 16 0 32','stroke'],['M33 78h34','stroke']],
 id:[['M8 24h84a6 6 0 0 1 6 6v40a6 6 0 0 1-6 6H8a6 6 0 0 1-6-6V30a6 6 0 0 1 6-6z','fill'],['M22 40a8 8 0 1 0 .01 0zM12 64q10-14 20 0M46 40h38M46 52h30M46 64h22','stroke']],
 med:[['M50 8a42 42 0 1 0 .01 0z','fill'],['M50 28v44M28 50h44','stroke']],
 contract:[['M24 6h40l16 16v68a4 4 0 0 1-4 4H24a4 4 0 0 1-4-4V10a4 4 0 0 1 4-4z','fill'],['M32 36h36M32 50h36M32 64h22M58 80q6-10 12-2','stroke']],
 mic:[['M50 8a14 14 0 0 1 14 14v26a14 14 0 0 1-28 0V22A14 14 0 0 1 50 8z','fill'],['M30 46a20 20 0 0 0 40 0M50 66v22M38 90h24','stroke']],
 check:[['M50 6a44 44 0 1 0 .01 0z','fill'],['M28 52l16 16 30-34','stroke']],
 shield:[['M50 6l36 12v28c0 24-16 40-36 48C30 86 14 70 14 46V18z','fill'],['M32 50l14 14 24-28','stroke']],
 doc:[['M24 6h40l16 16v68a4 4 0 0 1-4 4H24a4 4 0 0 1-4-4V10a4 4 0 0 1 4-4z','fill'],['M32 40h36M32 54h36M32 68h22','stroke']],
 lock:[['M24 44h52a4 4 0 0 1 4 4v38a4 4 0 0 1-4 4H24a4 4 0 0 1-4-4V48a4 4 0 0 1 4-4z','fill'],['M34 44V30a16 16 0 0 1 32 0v14','stroke']],
};
function drawIcon(ctx,name,x,y,s,fillCol,strokeCol,lw=6){ctx.save();ctx.translate(x,y);ctx.scale(s/100,s/100);ctx.lineCap='round';ctx.lineJoin='round';for(const [d,mode] of ICONS[name]){const p=new Path2D(d);if(mode==='fill'){ctx.fillStyle=fillCol;ctx.fill(p)}else{ctx.strokeStyle=strokeCol;ctx.lineWidth=lw;ctx.stroke(p)}}ctx.restore()}
