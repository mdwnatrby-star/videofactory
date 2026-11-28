// Procedural spatial renderer: 3D meshes, perspective camera, per-object transforms and world presets.
// This is a lightweight polygon renderer; it does not claim physics, rigging or imported asset support.
(() => {
const canvas = document.getElementById("c"), ctx = canvas.getContext("2d");
const TAU = Math.PI * 2, meshCache = new Map();
const WORLDS = ["space","studio","city","room","forest","gallery","abstract","void"];
const add = (a,b) => a.map((v,i) => v+b[i]);
const sub = (a,b) => a.map((v,i) => v-b[i]);
const mul = (a,k) => a.map(v => v*k);
const dot = (a,b) => a.reduce((s,v,i) => s+v*b[i],0);
const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const norm = a => mul(a,1/(Math.hypot(...a)||1));
const rad = d => d*Math.PI/180;
const clamp01 = v => Math.max(0,Math.min(1,v));

function makeCube() {
  const v=[[-.5,-.5,-.5],[.5,-.5,-.5],[.5,.5,-.5],[-.5,.5,-.5],[-.5,-.5,.5],[.5,-.5,.5],[.5,.5,.5],[-.5,.5,.5]];
  const faces=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[3,7,6,2],[0,4,7,3],[1,2,6,5]], out=[];
  for(const f of faces) for(let i=1;i<f.length-1;i++) out.push([v[f[0]],v[f[i]],v[f[i+1]]]);
  return out;
}
function makeSphere() {
  const v=[], out=[], lat=8, lon=12;
  for(let a=0;a<=lat;a++) {
    const p=-Math.PI/2+Math.PI*a/lat;
    for(let b=0;b<=lon;b++) {
      const q=TAU*b/lon;
      v.push([Math.cos(p)*Math.cos(q)*.5,Math.sin(p)*.5,Math.cos(p)*Math.sin(q)*.5]);
    }
  }
  for(let a=0;a<lat;a++) for(let b=0;b<lon;b++) {
    const i=a*(lon+1)+b,j=i+lon+1;
    out.push([v[i],v[j],v[j+1]],[v[i],v[j+1],v[i+1]]);
  }
  return out;
}
function makeCylinder(cone=false,n=12) {
  const out=[];
  for(let i=0;i<n;i++) {
    const a=TAU*i/n,b=TAU*(i+1)/n;
    const p=[Math.cos(a)*.5,-.5,Math.sin(a)*.5],q=[Math.cos(b)*.5,-.5,Math.sin(b)*.5];
    const r=cone?[0,.5,0]:[Math.cos(a)*.5,.5,Math.sin(a)*.5];
    const s=cone?[0,.5,0]:[Math.cos(b)*.5,.5,Math.sin(b)*.5];
    out.push([p,s,q],[p,r,s],[[0,-.5,0],p,q]);
    if(!cone) out.push([[0,.5,0],s,r]);
  }
  return out;
}
function makePyramid() {
  const a=[-.5,-.5,-.5],b=[.5,-.5,-.5],c=[.5,-.5,.5],d=[-.5,-.5,.5],top=[0,.5,0];
  return [[a,top,b],[b,top,c],[c,top,d],[d,top,a],[a,b,c],[a,c,d]];
}
function makeTorus() {
  const out=[],pt=(u,v)=>[(.36+.14*Math.cos(v))*Math.cos(u),.14*Math.sin(v),(.36+.14*Math.cos(v))*Math.sin(u)];
  for(let i=0;i<12;i++) for(let j=0;j<6;j++) {
    const a=TAU*i/12,b=TAU*(i+1)/12,c=TAU*j/6,d=TAU*(j+1)/6;
    const p=pt(a,c),q=pt(b,c),r=pt(b,d),s=pt(a,d);
    out.push([p,r,q],[p,s,r]);
  }
  return out;
}
function getMesh(shape) {
  if(meshCache.has(shape)) return meshCache.get(shape);
  let result;
  if(shape==="cube") result=makeCube();
  else if(shape==="sphere") result=makeSphere();
  else if(shape==="cylinder") result=makeCylinder();
  else if(shape==="cone") result=makeCylinder(true,8);
  else if(shape==="pyramid") result=makePyramid();
  else if(shape==="torus") result=makeTorus();
  else if(shape==="plane") result=[[[-.5,0,-.5],[.5,0,.5],[.5,0,-.5]],[[-.5,0,-.5],[-.5,0,.5],[.5,0,.5]]];
  else throw new Error("Unknown spatial3d primitive: "+shape);
  meshCache.set(shape,result); return result;
}
function item(id,shape,position,scale,color,rotation=[0,0,0]) {
  return {id,shape,position,scale,color,rotation};
}
function presetObjects(world) {
  const floor=color=>item("world-floor","cube",[0,-.22,0],[18,.4,18],color);
  const wall=color=>item("world-wall","cube",[0,4.5,-8],[18,9,.25],color);
  if(world==="studio") return [floor("#1c2638"),wall("#25364d"),
    item("panel-left","cube",[-7,3,-4],[.18,6,5],"#33465f"),
    item("panel-right","cube",[7,3,-4],[.18,6,5],"#33465f"),
    item("stage","cube",[0,.08,0],[7,.18,4],"#52677e")];
  if(world==="room") return [floor("#554c45"),wall("#7b746b"),
    item("side-wall","cube",[-8,4,0],[.2,9,16],"#625b55"),
    item("table","cube",[0,1,-1],[3.4,.18,1.8],"#946b4b"),
    item("table-leg-a","cube",[-1.35,.5,-1],[.16,1,.16],"#76563c"),
    item("table-leg-b","cube",[1.35,.5,-1],[.16,1,.16],"#76563c")];
  if(world==="city") {
    const out=[floor("#273548")],blocks=[[-6,2,-5,2.5,4,2],[-3,3,-7,2,6,2],[1,2.5,-6,2,5,2],[4.5,4,-8,2.4,8,2],[7,2,-4,2,4,2]];
    blocks.forEach((b,i)=>out.push(item("building-"+i,"cube",[b[0],b[1],b[2]],[b[3],b[4],b[5]],["#364c68","#4d5f79","#31445b","#53647b"][i%4])));
    return out;
  }
  if(world==="forest") {
    const out=[floor("#304a37")],trees=[[-5,0,-4],[-2,0,-7],[2,0,-5],[5,0,-8],[-7,0,-10],[7,0,-3]];
    trees.forEach((p,i)=>{
      out.push(item("trunk-"+i,"cylinder",[p[0],.8,p[2]],[.25,1.6,.25],"#705038"));
      out.push(item("crown-"+i,"cone",[p[0],2.3,p[2]],[1.65,2.8,1.65],i%2?"#32734a":"#3f8754"));
    });
    return out;
  }
  if(world==="gallery") return [floor("#262832"),
    item("pedestal-a","cube",[-3,.75,0],[1.8,1.5,1.8],"#d8d6cf"),
    item("pedestal-b","cube",[0,.55,-1],[1.6,1.1,1.6],"#bab9b4"),
    item("pedestal-c","cube",[3,.9,0],[1.8,1.8,1.8],"#e6e1d4")];
  if(world==="abstract") return [floor("#171b2d"),
    item("ring-a","torus",[-2,2,-2],[3,3,3],"#e6a84a",[65,15,0]),
    item("ring-b","torus",[2,2,-3],[2.4,2.4,2.4],"#4fc4c1",[15,50,25])];
  if(world==="space"||world==="void") return [];
  return [floor("#202c3e"),wall("#27344a")];
}
function transformPoint(p,o,elapsed) {
  const baseP=o.position||[0,0,0],baseS=o.scale||[1,1,1],baseR=o.rotation||[0,0,0];
  let pos=[...baseP],scale=[...baseS],rotation=[...baseR];
  const speed=typeof o.speed==="number"?o.speed:1,m=o.motion;
  if(m==="spin") rotation[1]+=elapsed*42*speed;
  if(m==="spin_x") rotation[0]+=elapsed*35*speed;
  if(m==="float") pos[1]+=Math.sin(elapsed*1.8*speed+(o.phase||0))*(o.amplitude||.25);
  if(m==="pulse") {
    const k=1+Math.sin(elapsed*2.2*speed+(o.phase||0))*(o.amplitude||.08);
    scale=scale.map(v=>v*k);
  }
  if(m==="orbit") {
    const a=elapsed*speed+(o.phase||0),r=o.radius||1.4;
    pos[0]+=Math.cos(a)*r;pos[2]+=Math.sin(a)*r;
  }
  const v=p.map((n,i)=>n*scale[i]),a=rad(rotation[0]),b=rad(rotation[1]),c=rad(rotation[2]);
  const y=v[1]*Math.cos(a)-v[2]*Math.sin(a),z=v[1]*Math.sin(a)+v[2]*Math.cos(a);
  const xx=v[0]*Math.cos(b)+z*Math.sin(b),zz=-v[0]*Math.sin(b)+z*Math.cos(b);
  return [xx*Math.cos(c)-y*Math.sin(c)+pos[0],xx*Math.sin(c)+y*Math.cos(c)+pos[1],zz+pos[2]];
}
function cameraBasis(sc,elapsed) {
  const cfg=sc.camera||{};
  let p=cfg.position||[0,3.2,10],target=cfg.target||[0,1,0];p=[...p];target=[...target];
  const progress=clamp01(elapsed/Math.max(.25,sc.d)),motion=cfg.motion||"static";
  if(motion==="orbit") {
    const dx=p[0]-target[0],dz=p[2]-target[2],a=progress*.85;
    p[0]=target[0]+dx*Math.cos(a)-dz*Math.sin(a);p[2]=target[2]+dx*Math.sin(a)+dz*Math.cos(a);
  } else if(motion==="dolly_in"||motion==="dolly_out") {
    const k=1+(motion==="dolly_in"?-.28:.28)*progress;p=add(target,mul(sub(p,target),k));
  } else if(motion==="crane") p[1]+=Math.sin(progress*Math.PI)*1.25;
  const forward=norm(sub(target,p)),right=norm(cross(forward,[0,1,0])),up=norm(cross(right,forward));
  const fov=Math.max(24,Math.min(90,cfg.fov||42));
  return {p,forward,right,up,focal:(H*.5)/Math.tan(rad(fov)*.5)};
}
function inCamera(v,c) { const r=sub(v,c.p);return[dot(r,c.right),dot(r,c.up),dot(r,c.forward)]; }
function project(v,c) {
  if(v[2]<=.12)return null;
  return [W*.5+v[0]*c.focal/v[2],H*.47-v[1]*c.focal/v[2],v[2]];
}
function rgb(hex) {
  const s=(hex||"#8ba7c7").replace("#","");
  if(!/^[0-9a-fA-F]{6}$/.test(s))return[139,167,199];
  return[parseInt(s.slice(0,2),16),parseInt(s.slice(2,4),16),parseInt(s.slice(4,6),16)];
}
function shade(hex,normal,light) {
  const k=.22+.78*Math.max(0,dot(norm(normal),light)),c=rgb(hex);
  return "rgb("+c.map(v=>Math.round(v*k)).join(",")+")";
}
function paintBackground(world,t) {
  let top="#101827",bottom="#303d52";
  if(world==="space"){top="#030716";bottom="#141d3b";}
  else if(world==="forest"){top="#708d9b";bottom="#243d32";}
  else if(world==="city"){top="#384f71";bottom="#d18d69";}
  else if(world==="room"){top="#34333d";bottom="#817467";}
  else if(world==="gallery"){top="#12151f";bottom="#4c4b55";}
  else if(world==="abstract"){top="#10152c";bottom="#252b48";}
  else if(world==="void"){top="#07090f";bottom="#111a29";}
  const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,top);g.addColorStop(1,bottom);ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  if(world==="space"||world==="void") for(let i=0;i<95;i++){
    const sx=(i*127+31)%W,sy=(i*233+17)%H,tw=.35+.65*(.5+.5*Math.sin(t*1.4+i*1.73));
    ctx.fillStyle="rgba(255,255,255,"+(tw*.75)+")";ctx.beginPath();ctx.arc(sx,sy,((i%4)+1)*.45,0,TAU);ctx.fill();
  }
  if(world==="city") {
    ctx.fillStyle="rgba(20,26,42,.35)";
    for(let i=0;i<15;i++){const bw=25+(i*37)%50,bh=90+(i*71)%250;ctx.fillRect(i*52,H*.57-bh,bw,bh);}
  }
}
function compileScene(sc) {
  const list=[...presetObjects(sc.world||"abstract"),...(sc.objects||[])];
  if(list.length>120)throw new Error("spatial3d scene exceeds 120 objects");
  sc._compiled=list.map(o=>({...o,_mesh:getMesh(o.shape||"cube")}));
}
function renderScene(sc,t) {
  const elapsed=t-sc.t0,world=sc.world||"abstract";paintBackground(world,t);
  const camera=cameraBasis(sc,elapsed),light=norm([-.38,.82,.42]),faces=[];
  for(const o of sc._compiled||[]) for(const tri of o._mesh) {
    const wp=tri.map(p=>transformPoint(p,o,elapsed));
    const normal=cross(sub(wp[1],wp[0]),sub(wp[2],wp[0]));
    const cp=wp.map(p=>inCamera(p,camera));
    if(cp.some(p=>p[2]<=.12))continue;
    const cameraNormal=cross(sub(cp[1],cp[0]),sub(cp[2],cp[0]));
    if(cameraNormal[2]>=-1e-6)continue;
    const screen=cp.map(p=>project(p,camera));if(screen.some(p=>!p))continue;
    faces.push({screen,depth:(cp[0][2]+cp[1][2]+cp[2][2])/3,color:shade(o.color,normal,light)});
  }
  faces.sort((a,b)=>b.depth-a.depth);
  for(const f of faces) {
    ctx.beginPath();ctx.moveTo(f.screen[0][0],f.screen[0][1]);
    ctx.lineTo(f.screen[1][0],f.screen[1][1]);ctx.lineTo(f.screen[2][0],f.screen[2][1]);ctx.closePath();
    ctx.fillStyle=f.color;ctx.fill();ctx.strokeStyle="rgba(4,9,18,.22)";ctx.lineWidth=1;ctx.stroke();
  }
  for(const o of sc._compiled||[]) if(o.label) {
    const p=project(inCamera(transformPoint([0,0,0],o,elapsed),camera),camera);if(!p)continue;
    ctx.save();ctx.font='700 23px "Noto Kufi Arabic"';const w=ctx.measureText(o.label).width+24;
    ctx.fillStyle="rgba(5,9,18,.72)";ctx.beginPath();ctx.roundRect(p[0]-w/2,p[1]-42,w,34,10);ctx.fill();
    ctx.direction="rtl";ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillStyle="#fff";ctx.fillText(o.label,p[0],p[1]-25);ctx.restore();
  }
  if(sc.title) {
    ctx.save();ctx.direction="rtl";ctx.textAlign="center";ctx.textBaseline="middle";
    ctx.font='900 48px "Noto Kufi Arabic"';ctx.fillStyle="rgba(4,8,16,.52)";ctx.fillRect(50,72,620,84);
    ctx.fillStyle="#fff";ctx.fillText(sc.title,360,115,590);ctx.restore();
  }
  const subtitleData=subLines(ctx,t,620,43,'"Noto Naskh Arabic"'),lh=58,y=1120-(subtitleData.lines.length-1)*lh/2;
  ctx.save();ctx.fillStyle="rgba(3,7,15,.82)";ctx.fillRect(24,1060,672,190);
  ctx.direction="rtl";ctx.textAlign="center";ctx.textBaseline="middle";ctx.font='700 43px "Noto Naskh Arabic"';ctx.fillStyle="#fff";
  subtitleData.lines.forEach((line,i)=>ctx.fillText(line,360,y+i*lh,630));ctx.restore();
  if(STORY.progress_bar) {
    ctx.fillStyle="rgba(255,255,255,.2)";ctx.fillRect(36,20,W-72,5);
    ctx.fillStyle="#67d6d0";ctx.fillRect(36,20,(W-72)*clamp01(t/DUR),5);
  }
  const fade=clamp01((t-sc.t0)/.28);if(fade<1){ctx.fillStyle="rgba(0,0,0,"+(1-fade)+")";ctx.fillRect(0,0,W,H);}
}
window.VF_RENDERERS=window.VF_RENDERERS||{};window.VF_RENDERERS.spatial3d={
  async init(){
    for(const sc of SC){
      if(visualLanguageOf(sc)!=="spatial3d")continue;
      if(sc.type!=="spatial3d")throw new Error("spatial3d renderer expects spatial3d scenes");
      if(!WORLDS.includes(sc.world||"abstract"))throw new Error("unknown spatial3d world "+sc.world);
      compileScene(sc);
    }
  },
  render(t){renderScene(SC[shotIdx(t)],t);}
};
})();