import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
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
function tex(tx,col){const c=document.createElement('canvas');c.width=2048;c.height=1024;const g=c.getContext('2d');g.fillStyle=col;g.fillRect(0,0,2048,1024);
 [512,1536].forEach((x,i)=>{const txt=tx[i]??tx[0];g.fillStyle='#fff';g.beginPath();g.arc(x,512,205,0,7);g.fill();g.strokeStyle='#C89B3C';g.lineWidth=9;g.beginPath();g.arc(x,512,182,0,7);g.stroke();
 g.fillStyle='#0B2459';g.font='700 265px SG';g.textAlign='center';const m=g.measureText(txt);g.fillText(txt,x,512+(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2);});
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
const geo=new THREE.SphereGeometry(1,64,48);
const mk=(txt,k)=>{const col=['#0B2459','#C8932E','#EEF1F6'][k];const m=new THREE.Mesh(geo,new THREE.MeshPhysicalMaterial({map:tex(txt,col),roughness:.28,metalness:0,clearcoat:1,clearcoatRoughness:.08}));m.castShadow=m.receiveShadow=true;m.visible=false;sc.add(m);return m};
await Promise.all(['700 100px SG','600 40px MR','800 40px MR'].map(f=>document.fonts.load(f)));
const matte=m=>{m.material.clearcoat=.25;m.material.clearcoatRoughness=.35;m.material.roughness=.5;m.material.envMapIntensity=.75;return m};
const row=['3N','8O','0V','4E','7M'].map((s,i)=>{const m=matte(mk(s,i==2?1:0));m.scale.setScalar(R);return m});
const X=mk('X',1);X.material.clearcoat=0;X.material.roughness=.6;X.material.envMapIntensity=.7;

$$('.ln').forEach(e=>{e.innerHTML='<span>'+e.innerHTML+'</span>'});
const lines=(sel,t,a,b,st=.08)=>$$(sel+' .ln>span').forEach((e,i)=>{const p=out(pr(t,a+i*st,.6)),q=inn(pr(t,b+i*.03,.3));e.style.transform=`translateY(${(1-p)*115-q*115}%)`});
const vis=(s,on)=>$(s).style.visibility=on?'visible':'hidden';
const tf=(s,v,o)=>{const e=$(s);e.style.transform=v;if(o!==undefined)e.style.opacity=o};
const HD=(s,t,a,b)=>{vis(s,t>a-.05&&t<b+.5);lines(s,t,a,b)};
const S0=[8.6,11.75,13.95,16.0,18.55]; // cambios de web
const pose=(t,ks)=>{let r=ks[0].slice(1);for(let i=1;i<ks.length;i++){const p=io(pr(t,ks[i][0],ks[i][8]||.9));r=r.map((v,j)=>j<7?mix(v,ks[i][j+1],p):v)}return r};
window.render=t=>{
 // A
 HD('#a1',t+1,0.2,3.15);HD('#a2',t,2.4,5.0);
 // B
 HD('#b1',t,5.45,8.25);
 // laptop: x y scale rotY rotX
 {const L=pose(t,[[0,540,2500,1,-14,8,0,0],[5.35,540,1190,.98,-6,4,0,0,1.0],[8.35,540,800,1,3,2,0,0,.8],[18.35,-900,800,.95,30,2,0,0,.7]]);
  vis('#lap',t>5.3&&t<19.2);$('#lap').style.transform=`translate(${L[0]}px,${L[1]}px) scale(${L[2]}) rotateY(${L[3]+Math.sin(t*.7)*2.2}deg) rotateX(${L[4]}deg)`;}
 for(let i=0;i<4;i++){const a=i?S0[i]:5,b=S0[i+1];const pin=i?io(pr(t,a-.3,.6)):1;
  const sc0=i?a+.65:9.5;const sy=io(pr(t,sc0,b-sc0-.35));
  $('#d'+i).style.transform=`translateY(${(1-pin)*572}px)`;$('#d'+i+' img').style.transform=`translateY(${-sy*[430,330,250,330][i]}px)`;
  $('#m'+i).style.transform=`translateY(${(1-pin)*902}px)`;$('#m'+i+' img').style.transform=`translateY(${-sy*[520,300,330,300][i]}px)`;
  HD('#n'+i,t,i?a-.1:8.55,b-.35);
  const fp=out(pr(t,(i?a:8.8)+.25,.6)),fq=inn(pr(t,b-.35,.3));tf('#k'+i,`translateX(${(1-fp)*-60-fq*80}px)`,fp*(1-fq));}
 vis('#tag',t>8.4&&t<18.9);tf('#tag','',out(pr(t,8.6,.5))*(1-pr(t,18.3,.3)));
 // telefono
 {const P=pose(t,[[0,1500,1330,.74,-20,0,4,0],[8.65,842,1310,.76,-9,3,0,0,.9],[18.35,1500,1310,.76,-30,3,0,0,.6],[23.2,540,1155,1.2,-8,3,0,0,1.0],[27.6,540,1155,1.2,7,2,0,0,.7],[32.35,540,2600,1.2,0,2,0,0,.6]]);
  vis('#ph',(t>8.6&&t<19.2)||(t>23.1&&t<33.1));$('#ph').style.transform=`translate(${P[0]}px,${P[1]}px) scale(${P[2]}) rotateY(${P[3]+Math.sin(t*.8+1)*2}deg) rotateX(${P[4]}deg)`;}
 // movil en E: peluqueria
 if(t>23){for(let i=0;i<4;i++)$('#m'+i).style.transform=`translateY(${i==2?0:902}px)`;$('#m2 img').style.transform=`translateY(${-io(pr(t,24.0,1.9))*560}px)`;}
 // D
 HD('#h_d',t,18.75,22.95);vis('#cv',t>18.6&&t<23.7);
 {const p=out(pr(t,18.85,.8)),q=inn(pr(t,23.0,.45));tf('#cv',`translateY(${(1-p)*1000-q*1300}px) rotateX(${(1-p)*18}deg)`);
  const br=io(pr(t,20.75,.55)),ph=io(pr(t,21.5,.6)),tx=pr(t,22.0,.75);
  $('#brandtop').style.clipPath=$('#brand').style.clipPath=`circle(${br*150}% at 8% 5%)`;$('#cimg').style.clipPath=`inset(0 ${(1-ph)*100}% 0 0 round 30px)`;$('#cimg img').style.transform=`scale(${1.18-.18*ph})`;
  const s1='Tu sonrisa, en buenas manos',s2='Odontología tranquila y explicada paso a paso.';$('#ty1').textContent=s1.slice(0,Math.round(s1.length*cl(tx*1.5)));$('#ty2').textContent=s2.slice(0,Math.round(s2.length*cl(tx*1.5-.5)));$('#skt').style.opacity=1-pr(t,21.95,.15);$('#ctb').style.opacity=pr(t,22.65,.2);$('#ctb').style.transform=`scale(${mix(.8,1,back(pr(t,22.65,.35)))})`;
  [20.75,21.5,22.0].forEach((a,i)=>{const v=back(pr(t,a-.1,.45));tf('#c'+i,`translateY(${(1-v)*50}px) scale(${mix(.85,1,v)})`,cl(v*1.4)*(1-pr(t,22.95,.25)))});
  const v=back(pr(t,24.95,.4));tf('#c3',`scale(${mix(.8,1,v)})`,cl(v*1.5)*(1-pr(t,25.75,.2)));}
 // E
 HD('#h_e1',t,23.6,25.55);HD('#h_e2',t,25.75,27.55);
 {const l=io(pr(t,24.95,.55));tf('#load',`scaleX(${l})`,t>24.95?1-pr(t,25.6,.25):0);
  const g=back(pr(t,26.05,.55)),gq=inn(pr(t,27.5,.3));vis('#goo',t>26&&t<27.9);tf('#goo',`translateY(${(1-g)*260+gq*-40}px)`,cl(g*1.5)*(1-gq));const qs='peluquería en el centro';$('#gq').textContent=qs.slice(0,Math.round(qs.length*pr(t,26.2,.5)));const r=out(pr(t,26.7,.4));tf('#gr',`translateY(${(1-r)*30}px)`,r)}
 // F
 HD('#h_f1',t,27.8,29.35);HD('#h_f2',t,29.55,32.2);
 {const a=io(pr(t,27.6,.6)),c=io(pr(t,29.45,.6));tf('#bk',`translateX(${(1-a)*402}px)`);tf('#ch',`translateX(${(1-c)*402}px)`);
  const tap=Math.max(0,1-Math.abs(t-28.7)/.1);$('#slot').style.transform=`scale(${1-.1*tap})`;$('#slot').className=t>28.7?'sl on':'sl';const o=back(pr(t,28.8,.4));tf('#okb',`translateY(${(1-o)*160}px)`,cl(o*1.5));
  [[30.1,'#w1'],[30.75,'#w2'],[31.35,'#w3']].forEach(([k,s])=>{const v=back(pr(t,k,.35));tf(s,`scale(${mix(.7,1,v)})`,cl(v*1.5))});
  const f=pr(t,28.7,.5);tf('#rp',`scale(${f*3.4})`,f>0&&f<1?(1-f)*.6:0);}
 // G
 const c1=io(pr(t,32.3,.65));$('#navy').style.clipPath=`circle(${c1*2100}px at 540px 1500px)`;vis('#navy',t>32.25&&t<39.5);
 HD('#g0',t,32.7,33.65);
 vis('#s4a',t>33.7&&t<36.4);lines('#s4a .h',t,33.85,35.75);lines('#s4a .f',t,34.4,35.75);
 {const cb=out(pr(t,34.4,.55)),cx=inn(pr(t,35.7,.3));tf('#cbar',`translateY(${(1-cb)*200+cx*-60}px)`,cb*(1-cx));
 const ty=t>34.95;$('#typed').style.display=ty?'inline':'none';$('#pht').style.display=ty?'none':'inline';$('#caret').style.opacity=t<35.35&&(t*2.2%1)<.6?1:0;
 $('#send').style.transform=`scale(${1-.18*Math.max(0,1-Math.abs(t-35.35)/.1)})`;$('#send').style.background=ty?'#C89B3C':'#D9DEE5';
 vis('#s4b',t>35.85&&t<39.3);lines('#s4b .h1',t,35.95,36.85);lines('#s4b .h2',t,37.0,38.45);
 const pc=out(pr(t,35.95,.7));tf('#prof',`translateY(${(1-pc)*1100+inn(pr(t,38.5,.4))*1500}px)`);
 const tap=Math.max(0,1-Math.abs(t-36.6)/.1),fd=t>36.6;$('#fol').style.transform=`scale(${1-.07*tap})`;$('#fol').className=fd?'done':'';vis('#f0',!fd&&t>35.85);vis('#f1',fd&&t<39.3);
 const rp=pr(t,36.6,.6);tf('#rip',`scale(${rp*4})`,rp>0?(1-rp)*.7:0);}
 // H
 const c2=io(pr(t,38.65,.65));$('#lite2').style.clipPath=`circle(${c2*2100}px at 540px 1175px)`;vis('#lite2',t>38.65);
 vis('#s5',t>39);{const lp=io(pr(t,39.1,.9));$('#logo').style.clipPath=`inset(-20% ${(1-lp)*100}% -20% 0)`;lines('#s5 .h',t,40.35,99,.1);
 tf('#sub','',pr(t,41.5,.5));['#ch1','#ch2'].forEach((s,i)=>{const v=back(pr(t,41.2+i*.15,.45));tf(s,`scale(${v})`)});tf('#oo','',pr(t,41.35,.3));
 for(let i=0;i<4;i++){const v=out(pr(t,39.35+i*.12,1.1));tf('#q'+i,`translateY(${(1-v)*1100+[60,0,80,20][i]-(t-39)*[7,11,6,9][i]}px)`)}}
 // 3D
 $('#gl').style.zIndex=t<10?1:7;row.forEach(b=>b.visible=false);X.visible=false;wall.visible=t<6;
 if(t<5.9)row.forEach((m,i)=>{m.visible=true;const q=pr(t+1.05,i*.11,.85);const bo=q<.5?1-4*q*q:q<.82?.14*(1-Math.pow((q-.66)/.16,2)):0;const ex=inn(pr(t,5.0+i*.05,.45));
   m.position.set((i-2)*2.09,-3.1+Math.max(0,bo)*7-ex*10,0);const rr=1-out(pr(t+1.05,i*.11,1.25));const fl=io(pr(t,2.55+i*.13,.8));
   m.rotation.set(rr*5,-Math.PI*2*rr+fl*Math.PI+Math.sin(t*1.1+i)*.08,rr*.8)});
 if(t>33.6&&t<36.3){X.visible=true;const q=pr(t,33.75,.8);const bo=q<.5?1-4*q*q:q<.82?.12*(1-Math.pow((q-.66)/.16,2)):0;X.scale.setScalar(2.6*(1+(t>34.95?.05*Math.exp(-(t-34.95)*7):0)));
  X.position.set(0,1.9+Math.max(0,bo)*13+inn(pr(t,35.7,.4))*14,0);const rr=1-out(pr(t,33.75,1.1));X.rotation.set(rr*6,-Math.PI*2*rr+Math.sin((t-34)*1.4)*.12,rr-.05);}
 r3.render(sc,cam);
};
await Promise.all([...document.images].map(i=>i.decode()));render(0);window.ready=true;
