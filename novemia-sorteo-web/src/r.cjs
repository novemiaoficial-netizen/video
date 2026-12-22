const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const D=__dirname;const s=http.createServer((q,r)=>{const f=path.join(D,q.url=='/'?'index.html':path.basename(q.url));if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',{'.html':'text/html','.js':'text/javascript','.png':'image/png'}[path.extname(f)]||'font/woff2');r.end(fs.readFileSync(f))}).listen(0);
const m=process.argv[2],b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const list=m=='full'?[...Array(600)].map((_,i)=>i):process.argv.slice(3).map(t=>Math.round(t*30));const dir=D+'/'+(m=='full'?'fr':'st');fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);
let n=0;await Promise.all([...Array(m=='full'?4:2)].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(e.message));p.on('console',e=>e.type()=='error'&&console.log(e.text()));await p.goto('http://localhost:'+s.address().port,{timeout:180000});await p.waitForFunction('window.ready',null,{timeout:180000});
 if(n==0)fs.writeFileSync(D+'/hits.json',JSON.stringify(await p.evaluate('hits')));
 while(n<list.length){const i=list[n++];await p.evaluate(t=>render(t),i/30);await p.screenshot({path:`${dir}/${String(i).padStart(4,'0')}.jpg`,quality:95,type:'jpeg'})}}));
await b.close();s.close()})()
