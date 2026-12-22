import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import * as C from 'cannon-es';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
let seed=11;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), pr=(t,a,d)=>cl((t-a)/d);
const out=x=>1-Math.pow(1-x,4), io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2, inn=x=>x*x*x;
const back=x=>x<=0?0:x>=1?1:1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2);
const mix=(a,b,k)=>a+(b-a)*k;
// ---------- 3D
const W=1080,H=1920,R=.98;
const r3=new THREE.WebGLRenderer({canvas:$('#gl'),alpha:true,antialias:true,preserveDrawingBuffer:true});
r3.setPixelRatio(1);r3.setSize(W,H,false);r3.toneMapping=THREE.ACESFilmicToneMapping;r3.toneMappingExposure=1.0;
r3.shadowMap.enabled=true;r3.shadowMap.type=THREE.PCFSoftShadowMap;
const sc=new THREE.Scene(), cam=new THREE.PerspectiveCamera(25,W/H,1,200);cam.position.z=9.6/Math.tan(12.5*Math.PI/180);
const pm=new THREE.PMREMGenerator(r3);sc.environment=pm.fromScene(new RoomEnvironment(),.03).texture;sc.environmentIntensity=.75;
const L=new THREE.DirectionalLight(0xfff1d8,2.1);L.position.set(-6,16,20);L.castShadow=true;L.shadow.mapSize.set(2048,2048);
Object.assign(L.shadow.camera,{left:-9,right:9,top:14,bottom:-14,near:1,far:60});L.shadow.radius=6;L.shadow.bias=-.0006;L.shadow.normalBias=.03;sc.add(L);
const wall=new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.ShadowMaterial({color:0x0B2459,opacity:.16}));wall.position.z=-2.4;wall.receiveShadow=true;sc.add(wall);
function tex(txt,col){const c=document.createElement('canvas');c.width=2048;c.height=1024;const g=c.getContext('2d');g.fillStyle=col;g.fillRect(0,0,2048,1024);
 for(const x of [512,1536]){g.fillStyle='#fff';g.beginPath();g.arc(x,512,195,0,7);g.fill();g.strokeStyle='#C89B3C';g.lineWidth=9;g.beginPath();g.arc(x,512,172,0,7);g.stroke();
 g.fillStyle='#0B2459';g.font=`700 ${txt.length>1?210:260}px SG`;g.textAlign='center';g.textBaseline='alphabetic';const m=g.measureText(txt);g.fillText(txt,x,512+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2);}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
const geo=new THREE.SphereGeometry(1,64,48);
const mk=(txt,k)=>{const col=['#0B2459','#C8932E','#EEF1F6'][k];const m=new THREE.Mesh(geo,new THREE.MeshPhysicalMaterial({map:tex(txt,col),roughness:.28,metalness:0,clearcoat:1,clearcoatRoughness:.08}));m.castShadow=m.receiveShadow=true;m.visible=false;sc.add(m);return m};
await Promise.all(['700 100px SG','600 40px MR','800 40px MR'].map(f=>document.fonts.load(f)));
const N=44, balls=[...Array(N)].map((_,i)=>{const m=mk(String(1+((i*37)%89)),i%3);m.scale.setScalar(R);return m});
const X=mk('X',1);X.material.clearcoat=0;X.material.roughness=.6;X.material.envMapIntensity=.7;
window.hits=[];
function sim(n,t0,dur,opt){ // records positions at 60fps
 const w=new C.World({gravity:new C.Vec3(0,-32,0)});w.allowSleep=false;w.solver.iterations=20;
 const mat=new C.Material();w.addContactMaterial(new C.ContactMaterial(mat,mat,{friction:.25,restitution:.42}));
 const pl=(x,y,z,ax,an)=>{const b=new C.Body({mass:0,shape:new C.Plane(),material:mat});b.position.set(x,y,z);if(ax)b.quaternion.setFromAxisAngle(new C.Vec3(...ax),an);w.addBody(b);return b};
 const floor=pl(0,opt.floor,0,[1,0,0],-Math.PI/2);pl(-5.5,0,0,[0,1,0],Math.PI/2);pl(5.5,0,0,[0,1,0],-Math.PI/2);pl(0,0,-2.3);pl(0,0,1.7,[0,1,0],Math.PI);
 const bs=[...Array(n)].map((_,i)=>{const b=new C.Body({mass:1,shape:new C.Sphere(R),material:mat,angularDamping:.3,linearDamping:.03});
  b.position.set(-4+(i%4)*2.6+rnd()*.5,opt.y0+Math.floor(i/4)*opt.gap+rnd(),-1.1+rnd()*1.6);b.velocity.set((rnd()-.5)*4,-10,0);b.angularVelocity.set((rnd()-.5)*9,(rnd()-.5)*9,(rnd()-.5)*9);
  b.addEventListener('collide',e=>{const v=Math.abs(e.contact.getImpactVelocityAlongNormal());if(v>5)hits.push([t0+(step-opt.pre)/60,v,b.position.x])});w.addBody(b);return b});
 let step=0;const rec=[];
 for(;step<dur*60+opt.pre;step++){const tt=(step-opt.pre)/60;
  if(opt.kick&&opt.kick.some(k=>Math.abs(tt-k)<.001))bs.forEach(b=>{b.velocity.y+=9+rnd()*7;b.velocity.x+=(rnd()-.5)*9;b.angularVelocity.set((rnd()-.5)*14,(rnd()-.5)*14,(rnd()-.5)*8)});
  if(opt.open&&tt>=opt.open&&floor.position.y>-90){floor.position.y=-100;bs.forEach(b=>b.velocity.y-=14)}
  w.step(1/60);if(step>=opt.pre)rec.push(bs.map(b=>[b.position.x,b.position.y,b.position.z,b.quaternion.x,b.quaternion.y,b.quaternion.z,b.quaternion.w]))}
 return rec}
const A=sim(N,0,3.8,{floor:-9.7,y0:-6,gap:1.75,pre:66,kick:[1,2],open:2.75});
const E=sim(24,16.35,3.7,{floor:-9.7,y0:10.5,gap:1.9,pre:0});
hits=hits.filter(h=>h[0]>=0&&h[0]<20);
const put=(rec,t)=>{const f=cl(Math.round(t*60),0,rec.length-1);balls.forEach((m,i)=>{const p=rec[f][i];m.visible=!!p&&p[1]>-13;if(p){m.position.set(p[0],p[1],p[2]);m.quaternion.set(p[3],p[4],p[5],p[6])}})};
// ---------- DOM helpers
$$('.ln').forEach(e=>{e.innerHTML='<span>'+e.innerHTML+'</span>'});
const lines=(sel,t,a,b,st=.07)=>$$(sel+' .ln>span').forEach((e,i)=>{const p=out(pr(t,a+i*st,.5)),q=inn(pr(t,b+i*.03,.28));e.style.transform=`translateY(${(1-p)*115-q*115}%)`});
const vis=(s,on)=>$(s).style.visibility=on?'visible':'hidden';
const tf=(s,v,o)=>{const e=$(s);e.style.transform=v;if(o!==undefined)e.style.opacity=o};
const DIG=[3,8,0,4,7];
$$('.reel').forEach((r,i)=>{r.innerHTML='<div>'+[...Array(31)].map((_,k)=>`<b>${(DIG[i]+k)%10}</b>`).join('')+'</div>'});
window.render=t=>{
 // backgrounds
 const c1=io(pr(t,10.75,.6)), c2=io(pr(t,16.3,.6));
 $('#navy').style.clipPath=`circle(${c1*2100}px at 372px 1382px)`;$('#navy').style.visibility=t>10.7&&t<17?'visible':'hidden';
 $('#lite2').style.clipPath=`circle(${c2*2100}px at 540px 1175px)`;vis('#lite2',t>16.3);
 // S1
 vis('#s1',t<3.3);const k1=1+.0*t;
 $$('#s1 .ln>span').forEach((e,i)=>{const p=out(pr(t,-1,.5)),q=inn(pr(t,2.72+i*.04,.3));e.style.transform=`translateY(${(1-p)*60-q*115}%)`});
 // S2/3 card
 vis('#s2',t>2.9&&t<6.2);lines('#s2',t,3.05,5.45);
 const on=t>2.9&&t<11.5;vis('#card',on);
 if(on){const d=pr(t,2.95,.75),dy=(1-back(d))*-1500;const fl=io(pr(t,5.55,.75))*180;const th=t>4.5?Math.exp(-(t-4.5)*9)*Math.sin((t-4.5)*45)*10:0;
  const idle=Math.sin(t*1.3)*(fl<90?4:2.2);
  const yy=mix(960,1180,io(pr(t,5.55,.75)));
  const sc_=1-.12*Math.sin(Math.PI*pr(t,5.55,.75));
  $('#card').style.transform=`translate(540px,${yy+dy+th}px) rotateZ(${fl<90?mix(-9,-3,out(d)):0}deg) scale(${sc_}) rotateY(${fl+idle}deg) rotateX(${Math.cos(t*1.1)*2}deg)`;
  vis('#ticket',fl<90);vis('#web',fl>=90);}
 $$('.reel>div').forEach((e,i)=>{const p=out(pr(t,3.1,.75+i*.13));e.style.transform=`translateY(${-(1-p)*30*150}px)`});
 const st=pr(t,4.38,.14);tf('#stamp',`rotate(-11deg) scale(${mix(2.6,1,inn(st))})`,st);
 // S3
 vis('#s3',t>5.8&&t<11.5);lines('#s3',t,5.95,99,.1);
 
 const T0=[6.0,7.75,8.75,9.6];// build, then swaps
 const bi=(a)=>back(pr(t,a,.45));
 $$('#site0 [data-b]').forEach(e=>{const v=bi(6.2+(+e.dataset.b)*.13);e.style.transform=`scale(${mix(.7,1,v)})`;e.style.opacity=cl(v)});
 [1,2].forEach(i=>{const p=io(pr(t,[0,7.75,9.0][i],.5));$('#site'+i).style.transform=`translateX(${(1-p)*100}%)`;vis('#site'+i,p>0&&t>7&&t<11.5);
   $$('#site'+i+' [data-b]').forEach(e=>{const v=bi([0,7.95,9.2][i]+(+e.dataset.b)*.07);e.style.transform=`translateY(${(1-v)*60}px)`})});
 const tb=t<8?0:t<9.25?1:2;$$('.url').forEach((e,i)=>e.style.opacity=i==tb?1:0);
 vis('#cur',t>9.6&&t<11.1);const cp=io(pr(t,9.7,.75));const cd=t>10.55?Math.max(0,1-Math.abs(t-10.65)/.1):0;
 tf('#cur',`translate(${mix(900,372,cp)}px,${mix(1720,1382,cp)}px) scale(${1-.2*cd})`);
 $('#btn2').style.transform+=` scale(${1-.08*cd})`;
 // S4
 vis('#s4a',t>11&&t<14);lines('#s4a .h',t,11.15,13.55);lines('#s4a .f',t,11.5,13.55);
 const cb=back(pr(t,12.0,.5)),cx=inn(pr(t,13.5,.3));
 tf('#cbar',`translateY(${(1-cb)*300+cx*-60}px) scale(${1-.03*(t>12.95?Math.max(0,1-Math.abs(t-13.03)/.09):0)})`,cl(cb*2)*(1-cx));
 $('#typed').style.display=t>12.5?'inline':'none';$('#ph').style.display=t>12.5?'none':'inline';$('#caret').style.opacity=t<13&&(t*2.2%1)<.6?1:0;
 $('#send').style.transform=`scale(${1-.18*(Math.max(0,1-Math.abs(t-13.02)/.1))+.15*Math.sin(Math.PI*pr(t,12.5,.25))})`;$('#send').style.background=t>12.5?'#C89B3C':'#D9DEE5';
 const okp=back(pr(t,13.05,.35));tf('#sent',`scale(${okp})`,cl(okp)*(1-cx));
 vis('#s4b',t>13.7&&t<16.95);lines('#s4b .h1',t,13.8,14.95);lines('#s4b .h2',t,15.1,16.1);
 const pc=back(pr(t,13.85,.6));tf('#prof',`translateY(${(1-pc)*1100+inn(pr(t,16.25,.4))*1500}px) rotate(${(1-pc)*6}deg)`);
 const tap=Math.max(0,1-Math.abs(t-14.65)/.11),fd=t>14.65;
 $('#fol').style.transform=`scale(${1-.09*tap+.06*Math.sin(Math.PI*pr(t,14.72,.3))})`;$('#fol').className=fd?'done':'';vis('#f0',!fd&&t>13.7);vis('#f1',fd&&t<16.95);
 const rp=pr(t,14.65,.6);tf('#rip',`scale(${rp*4})`,rp>0?(1-rp)*.7:0);
 const cp2=io(pr(t,14.0,.55)),co=pr(t,15.0,.3);vis('#cur2',t>13.95&&t<15.4);tf('#cur2',`translate(${mix(950,620,cp2)}px,${mix(1750,1185,cp2)}px) scale(${1-.2*tap})`,1-co);
 // S5
 vis('#s5',t>16.5);const lp=io(pr(t,17.0,.7));$('#logo').style.clipPath=`inset(-20% ${(1-lp)*100}% -20% 0)`;
 lines('#s5 .h',t,17.3,99,.09);const cc=[17.75,17.95].map(a=>back(pr(t,a,.45)));tf('#ch1',`scale(${cc[0]})`);tf('#ch2',`scale(${cc[1]})`);tf('#oo','',pr(t,17.9,.3));
 // 3D
 $('#gl').style.zIndex=t<10?1:6;balls.forEach(b=>b.visible=false);X.visible=false;
 wall.position.z=-2.4;wall.visible=t<5||t>16.7;
 if(t<3.8)put(A,t);else if(t>=16.35)put(E,t-16.35);
 else if(t>11&&t<14.2){X.visible=true;const s=2.6;X.scale.setScalar(s);
  const q=pr(t,11.05,.95);// drop + bounce
  const bo=q<.5?1-4*q*q:q<.82?.16*(1-Math.pow((q-.66)/.16,2)):.03*(1-Math.pow((q-.91)/.09,2));
  const lv=inn(pr(t,13.5,.4));const punch=.05*Math.exp(-Math.max(0,t-12.5)*7)*(t>12.5?1:0);X.scale.setScalar(s*(1+punch));
  X.position.set(0,1.9+Math.max(0,bo)*13+lv*14+Math.sin((t-12)*2)*.06*pr(t,12,.5),0);
  const rr=1-out(pr(t,11.05,1.35));X.rotation.set(rr*7,-Math.PI*2*rr+Math.sin((t-12)*1.6)*.16,rr*1.5-.06);}
 r3.render(sc,cam);
};
render(0);window.ready=true;
