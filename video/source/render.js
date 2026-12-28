const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const [,,mode,a,b,out]=process.argv; // stills t1,t2 | range f0 f1 out
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream'});r.end(d)})}).listen(0);
const br=await chromium.launch();const p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/video.html`);await p.evaluate(()=>window.ready);
const get=async(t,q)=>Buffer.from((await p.evaluate(([t,q])=>shot(t,q),[t,q])).split(',')[1],'base64');
if(mode=='stills'){for(const t of a.split(',')){fs.writeFileSync(`v/s_${t}.jpg`,await get(+t,.9))}}
else{const {spawn}=require('child_process');const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-threads','1',out]);ff.stderr.on('data',d=>console.log(''+d));
 for(let f=+a;f<+b;f++){const d=await get(f/30,.96);if(!ff.stdin.write(d))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await br.close();srv.close()})();
