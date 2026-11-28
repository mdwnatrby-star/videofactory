// Minimal WebGL2 layer compositor: perspective quads, texture-LOD depth of field, scene FBO, filmic post pass, HUD overlay.
const M4={
  id:()=>new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]),
  mul(a,b){const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+r]*b[c*4+k];o[c*4+r]=s}return o},
  persp(fy,asp,n,f){const t=1/Math.tan(fy/2);const o=new Float32Array(16);o[0]=t/asp;o[5]=t;o[10]=(f+n)/(n-f);o[11]=-1;o[14]=2*f*n/(n-f);return o},
  tr(x,y,z){const o=M4.id();o[12]=x;o[13]=y;o[14]=z;return o},
  sc(x,y,z){const o=M4.id();o[0]=x;o[5]=y;o[10]=z;return o},
  rx(a){const o=M4.id(),c=Math.cos(a),s=Math.sin(a);o[5]=c;o[6]=s;o[9]=-s;o[10]=c;return o},
  ry(a){const o=M4.id(),c=Math.cos(a),s=Math.sin(a);o[0]=c;o[2]=-s;o[8]=s;o[10]=c;return o},
  rz(a){const o=M4.id(),c=Math.cos(a),s=Math.sin(a);o[0]=c;o[1]=s;o[4]=-s;o[5]=c;return o},
};
const VSQ=`#version 300 es
in vec2 a_p;uniform mat4 u_mvp;out vec2 v_uv;
void main(){v_uv=vec2(a_p.x+.5,.5-a_p.y);gl_Position=u_mvp*vec4(a_p,0.,1.);}`;
const FSQ=`#version 300 es
precision highp float;in vec2 v_uv;uniform sampler2D u_tex;uniform vec4 u_tint;uniform float u_lod;uniform vec4 u_uv;out vec4 o;
void main(){vec2 uv=u_uv.xy+v_uv*u_uv.zw;vec4 c=textureLod(u_tex,uv,u_lod);o=vec4(c.rgb*u_tint.rgb*u_tint.a,c.a*u_tint.a);}`;
const VSP=`#version 300 es
in vec2 a_p;out vec2 v_uv;void main(){v_uv=a_p*.5+.5;gl_Position=vec4(a_p,0.,1.);}`;
const FSP=`#version 300 es
precision highp float;in vec2 v_uv;uniform sampler2D u_scene;uniform float u_t;uniform float u_flash;uniform float u_dip;uniform vec2 u_motion;uniform vec2 u_res;uniform float u_leak;
out vec4 o;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec3 samp(vec2 uv){vec3 c=vec3(0.);float ws=0.;for(int i=-4;i<=4;i++){float w=1.-abs(float(i))/5.;c+=textureLod(u_scene,uv+u_motion*float(i)/4.,0.).rgb*w;ws+=w;}return c/ws;}
void main(){
  vec2 uv=v_uv;vec2 d=uv-.5;float r2=dot(d,d);
  vec2 ca=d*0.0045*(1.+r2*4.);
  vec3 col;col.r=samp(uv+ca).r;col.g=samp(uv).g;col.b=samp(uv-ca).b;
  vec3 b=textureLod(u_scene,uv,3.).rgb*.45+textureLod(u_scene,uv,5.).rgb*.55;
  col+=max(b-.38,0.)*1.1;
  float l=dot(col,vec3(.299,.587,.114));
  col=mix(col,col*vec3(.86,1.0,1.08),1.-smoothstep(0.,.6,l));
  col+=vec3(.075,.035,-.02)*smoothstep(.35,1.,l);
  col=col*col*(3.-2.*col)*.55+col*.45;
  col*=mix(1.,.45,smoothstep(.15,.75,r2*2.2));
  float fl=1.+.012*sin(u_t*53.)+.008*sin(u_t*17.);col*=fl;
  vec2 g=uv*u_res;float gr=h(g+u_t*91.)-.5;col+=gr*.075*(1.-l*.5);
  float dust=step(.9992,h(floor(g/3.)+floor(u_t*12.)*7.))*.5;col+=dust*.25;
  col+=vec3(1.,.55,.25)*u_leak*pow(max(1.-length(uv-vec2(.05,.85))*1.4,0.),2.)*.7;
  col=mix(col,vec3(1.),u_flash);col*=u_dip;
  o=vec4(col,1.);}`;
class GL3D{
  constructor(cv){
    const gl=this.gl=cv.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false,alpha:false});
    this.cv=cv;this.W=cv.width;this.H=cv.height;
    const mk=(vs,fs)=>{const p=gl.createProgram();for(const [t,s] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const sh=gl.createShader(t);gl.shaderSource(sh,s);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(sh));gl.attachShader(p,sh)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));return p};
    this.pq=mk(VSQ,FSQ);this.pp=mk(VSP,FSP);
    this.uq={};for(const n of ['u_mvp','u_tex','u_tint','u_lod','u_uv'])this.uq[n]=gl.getUniformLocation(this.pq,n);
    this.up={};for(const n of ['u_scene','u_t','u_flash','u_dip','u_motion','u_res','u_leak'])this.up[n]=gl.getUniformLocation(this.pp,n);
    this.vao=gl.createVertexArray();gl.bindVertexArray(this.vao);
    const qb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,qb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-.5,-.5,.5,-.5,-.5,.5,.5,.5]),gl.STATIC_DRAW);
    gl.useProgram(this.pq);const la=gl.getAttribLocation(this.pq,'a_p');gl.enableVertexAttribArray(la);gl.vertexAttribPointer(la,2,gl.FLOAT,false,0,0);
    this.vaoP=gl.createVertexArray();gl.bindVertexArray(this.vaoP);
    const pb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,pb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
    const lp=gl.getAttribLocation(this.pp,'a_p');gl.enableVertexAttribArray(lp);gl.vertexAttribPointer(lp,2,gl.FLOAT,false,0,0);
    gl.bindVertexArray(this.vao);
    // scene FBO
    this.sceneTex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,this.sceneTex);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,this.W,this.H,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    this.fbo=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,this.fbo);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.sceneTex,0);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    this.cam={x:0,y:0,z:0,rx:0,ry:0,rz:0,fov:38};
    this.hud=null;
  }
  tex(src,mip=true){const gl=this.gl;const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    if(mip)gl.generateMipmap(gl.TEXTURE_2D);t._mip=mip;return t}
  upd(t,src){const gl=this.gl;gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);if(t._mip)gl.generateMipmap(gl.TEXTURE_2D)}
  begin(){const gl=this.gl;gl.bindFramebuffer(gl.FRAMEBUFFER,this.fbo);gl.viewport(0,0,this.W,this.H);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.disable(gl.DEPTH_TEST);gl.enable(gl.BLEND);gl.bindVertexArray(this.vao);gl.useProgram(this.pq);this.setCam(this.cam)}
  setCam(c){this.cam=c;this.P=M4.persp(c.fov*Math.PI/180,this.W/this.H,.1,200);
    this.V=M4.mul(M4.mul(M4.rz(-c.rz),M4.mul(M4.rx(-c.rx),M4.ry(-c.ry))),M4.tr(-c.x,-c.y,-c.z))}
  // o: pos[x,y,z], size[w,h], rot[rx,ry,rz], alpha, tint[r,g,b], lod, add, uv[x,y,w,h], pivot[px,py] (local, units of size) for rotation
  layer(tex,o){const gl=this.gl;const p=o.pos||[0,0,0],s=o.size||[1,1],r=o.rot||[0,0,0],pv=o.pivot||[0,0];
    let M=M4.mul(M4.tr(p[0],p[1],p[2]),M4.mul(M4.rz(r[2]),M4.mul(M4.ry(r[1]),M4.rx(r[0]))));
    if(pv[0]||pv[1])M=M4.mul(M,M4.tr(-pv[0]*s[0],-pv[1]*s[1],0));
    M=M4.mul(M,M4.sc(s[0],s[1],1));
    const mvp=M4.mul(this.P,M4.mul(this.V,M));
    gl.uniformMatrix4fv(this.uq.u_mvp,false,mvp);
    const t=o.tint||[1,1,1];gl.uniform4f(this.uq.u_tint,t[0],t[1],t[2],o.alpha===undefined?1:o.alpha);
    gl.uniform1f(this.uq.u_lod,o.lod||0);const uv=o.uv||[0,0,1,1];gl.uniform4f(this.uq.u_uv,uv[0],uv[1],uv[2],uv[3]);
    gl.blendFunc(gl.ONE,o.add?gl.ONE:gl.ONE_MINUS_SRC_ALPHA);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(this.uq.u_tex,0);
    gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
  post(t,{flash=0,dip=1,motion=[0,0],leak=0}={}){const gl=this.gl;
    gl.bindTexture(gl.TEXTURE_2D,this.sceneTex);gl.generateMipmap(gl.TEXTURE_2D);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,this.W,this.H);gl.disable(gl.BLEND);gl.bindVertexArray(this.vaoP);gl.useProgram(this.pp);
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.sceneTex);gl.uniform1i(this.up.u_scene,0);
    gl.uniform1f(this.up.u_t,t);gl.uniform1f(this.up.u_flash,flash);gl.uniform1f(this.up.u_dip,dip);gl.uniform2f(this.up.u_motion,motion[0],motion[1]);gl.uniform2f(this.up.u_res,this.W,this.H);gl.uniform1f(this.up.u_leak,leak);
    gl.drawArrays(gl.TRIANGLES,0,3);gl.bindVertexArray(this.vao);gl.useProgram(this.pq)}
  overlay(tex){const gl=this.gl;gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.bindVertexArray(this.vao);gl.useProgram(this.pq);
    gl.uniformMatrix4fv(this.uq.u_mvp,false,new Float32Array([2,0,0,0,0,2,0,0,0,0,1,0,0,0,0,1]));gl.uniform4f(this.uq.u_tint,1,1,1,1);gl.uniform1f(this.uq.u_lod,0);gl.uniform4f(this.uq.u_uv,0,0,1,1);
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(this.uq.u_tex,0);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
}
